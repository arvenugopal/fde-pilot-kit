"""The RAG service without HTTP: ingest, search, answer, guard, audit."""

from __future__ import annotations

import hashlib
import json
import threading
import time
from collections import OrderedDict
from pathlib import Path

from .answer import PROMPT_VERSION, REFUSAL, answer_question
from .config import Principal, Settings
from .ingest import DocumentStore, SyncReport
from .logs import event, get_logger
from .metrics import Registry
from .models import FakeModel, OllamaModel
from .retrieve import HybridIndex
from .safety import mask_pii, screen


class LRUCache:
    def __init__(self, size: int) -> None:
        self.size, self.data = size, OrderedDict()

    def get(self, key):
        if key in self.data:
            self.data.move_to_end(key)
            return self.data[key]
        return None

    def put(self, key, value) -> None:
        if self.size <= 0:
            return
        self.data[key] = value
        self.data.move_to_end(key)
        while len(self.data) > self.size:
            self.data.popitem(last=False)


# [region audit]
class AuditLog:
    """Append-only JSON lines. It stores a hash of the question and the
    masked question, never the raw text."""

    def __init__(self, path: str = "") -> None:
        self.path = Path(path) if path else None
        self.memory: list[dict] = []
        self.lock = threading.Lock()

    def write(self, record: dict) -> None:
        record = {"ts": round(time.time(), 3), **record}
        with self.lock:
            self.memory.append(record)
            if self.path:
                with self.path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(record, sort_keys=True) + "\n")
# [end audit]


def build_model(settings: Settings):
    if settings.model == "ollama":
        return OllamaModel(settings.ollama_url, settings.ollama_model,
                           settings.model_timeout_s)
    return FakeModel()


class RagService:
    def __init__(self, settings: Settings, model=None) -> None:
        self.settings = settings
        self.model = model or build_model(settings)
        self.log = get_logger(settings.log_level)
        self.store = DocumentStore()
        self.index = HybridIndex([])
        self.version = "empty"
        self.cache = LRUCache(settings.cache_size)
        self.audit = AuditLog(settings.audit_path)
        self.lock = threading.Lock()
        m = self.metrics = Registry()
        self.m_requests = m.counter("rag_requests_total",
                                    "HTTP requests by path and status")
        self.m_latency = m.histogram("rag_request_seconds",
                                     "HTTP request latency in seconds")
        self.m_answers = m.counter("rag_answers_total",
                                   "Answers by outcome")
        self.m_injection = m.counter("rag_injection_blocked_total",
                                     "Passages or questions blocked")
        self.m_cache = m.counter("rag_cache_total", "Cache hits and misses")
        self.m_support = m.histogram(
            "rag_top_support", "Best support score per question",
            buckets=(0.25, 0.5, 0.75, 1.0))
        self.m_ratelimited = m.counter("rag_rate_limited_total",
                                       "Requests refused with 429")

    # -- index -----------------------------------------------------------
    def reindex(self) -> SyncReport:
        with self.lock:
            report = self.store.sync(self.settings.corpus_dir)
            chunks = self.store.all_chunks()
            self.index = HybridIndex(chunks)   # swap in one step
            self.version = self.store.version()
        event(self.log, "reindex", added=report.added,
              changed=report.changed, removed=report.removed,
              failed=report.failed, chunks=len(chunks),
              index_version=self.version)
        return report

    def ready(self) -> bool:
        return len(self.index.chunks) > 0

    # -- ask -------------------------------------------------------------
    def ask(self, question: str, who: Principal,
            top_k: int | None = None) -> dict:
        k = top_k or self.settings.top_k
        masked = mask_pii(question.strip())   # mask at the door
        groups = who.groups
        if screen(masked):
            self.m_injection.inc(where="question")
            return self._finish(masked, who, {
                "answer": REFUSAL, "refused": True,
                "reason": "blocked_injection", "citations": []}, [])
        key = (" ".join(masked.lower().split()), tuple(sorted(groups)),
               k, self.version, PROMPT_VERSION)
        cached = self.cache.get(key)
        self.m_cache.inc(result="hit" if cached else "miss")
        if cached:
            return self._finish(masked, who, dict(cached, cached=True),
                                cached["retrieved"])
        index = self.index
        hits = index.search(masked, groups, k)
        if hits:
            self.m_support.observe(max(h.support for h in hits))
        if self.settings.screen_injection:
            clean = [h for h in hits if not screen(h.chunk.text)]
            if len(clean) < len(hits):
                self.m_injection.inc(len(hits) - len(clean),
                                     where="passage")
            hits = clean
        result = answer_question(masked, hits, self.model,
                                 self.settings.min_support)
        out = {"answer": mask_pii(result.text), "refused": result.refused,
               "reason": result.reason, "citations": result.citations,
               "retrieved": result.retrieved}
        self.cache.put(key, out)
        return self._finish(masked, who, dict(out, cached=False),
                            result.retrieved)

    def _finish(self, masked: str, who: Principal, out: dict,
                retrieved: list[str]) -> dict:
        out.setdefault("cached", False)
        out["retrieved"] = retrieved
        out["prompt_version"] = PROMPT_VERSION
        out["index_version"] = self.version
        out["model"] = getattr(self.model, "name", "unknown")
        self.m_answers.inc(outcome=out["reason"])
        self.audit.write({
            "event": "ask", "user": who.user,
            "groups": sorted(who.groups),
            "question_sha256": hashlib.sha256(masked.encode()).hexdigest(),
            "question_masked": masked,
            "reason": out["reason"],
            "cited": [c["chunk_id"] for c in out["citations"]],
            "retrieved": retrieved, "cached": out["cached"],
            "prompt_version": PROMPT_VERSION,
            "index_version": self.version})
        return out
