"""Provider adapters. Each one turns messages into a Completion.

FakeProvider has a set latency, price and failure rate. Its failures
come from a hash of (provider, request id, attempt), so the same
request fails the same way every time: good for tests and demos.
"""

from __future__ import annotations

import hashlib
import json
import math
import urllib.error
import urllib.request
from dataclasses import dataclass

from .config import Provider


class ProviderError(Exception):
    kind = "error"


class ProviderTimeout(ProviderError):
    kind = "timeout"


class ProviderDisabled(ProviderError):
    kind = "disabled"


@dataclass
class Completion:
    text: str
    tokens_in: int
    tokens_out: int
    provider: str
    cost_usd: float


def estimate_tokens(text: str) -> int:
    """About four characters per token for English. Good enough here."""
    return max(1, math.ceil(len(text) / 4))


def price(p: Provider, tokens_in: int, tokens_out: int) -> float:
    return (tokens_in * p.usd_in + tokens_out * p.usd_out) / 1_000_000


def _unit(*parts) -> float:
    """A number in [0, 1) from a hash. Same input, same number."""
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return int(h[:12], 16) / 16 ** 12


class FakeProvider:
    def __init__(self, cfg: Provider, clock):
        self.cfg, self.clock = cfg, clock

    @property
    def enabled(self) -> bool:
        return self.cfg.enabled

    def complete(self, messages, max_tokens, timeout_s, request_id,
                 attempt) -> Completion:
        c = self.cfg
        jitter = (2 * _unit(c.name, request_id, attempt, "j") - 1)
        latency = c.latency_ms * (1 + c.jitter_pct / 100 * jitter) / 1000
        if latency > timeout_s:
            self.clock.sleep(timeout_s)
            raise ProviderTimeout(f"{c.name} took over {timeout_s:.2f}s")
        self.clock.sleep(latency)
        if _unit(c.name, request_id, attempt, "f") * 100 < c.failure_pct:
            raise ProviderError(f"{c.name} returned 503 (simulated)")
        seen = " | ".join(m["content"] for m in messages)
        text = f"[{c.name}] Based on: {seen[:300]}"
        tin = sum(estimate_tokens(m["content"]) for m in messages)
        tout = min(max_tokens, c.answer_tokens or estimate_tokens(text))
        return Completion(text, tin, tout, c.name, price(c, tin, tout))


class OllamaProvider:
    """Optional: a local model through Ollama's /api/chat. No cost."""

    def __init__(self, cfg: Provider, clock):
        self.cfg, self.clock = cfg, clock

    @property
    def enabled(self) -> bool:
        return self.cfg.enabled

    def complete(self, messages, max_tokens, timeout_s, request_id,
                 attempt) -> Completion:
        if not self.cfg.enabled:
            raise ProviderDisabled(f"{self.cfg.name} is disabled")
        body = json.dumps({"model": self.cfg.model, "messages": messages,
                           "stream": False,
                           "options": {"num_predict": max_tokens}})
        req = urllib.request.Request(
            self.cfg.url.rstrip("/") + "/api/chat", data=body.encode(),
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                data = json.loads(resp.read())
        except TimeoutError as exc:
            raise ProviderTimeout(str(exc)) from exc
        except (urllib.error.URLError, ValueError) as exc:
            raise ProviderError(f"ollama: {exc}") from exc
        text = data.get("message", {}).get("content", "")
        tin = data.get("prompt_eval_count") or sum(
            estimate_tokens(m["content"]) for m in messages)
        tout = data.get("eval_count") or estimate_tokens(text)
        return Completion(text, tin, tout, self.cfg.name,
                          price(self.cfg, tin, tout))


def build(cfg: Provider, clock):
    return {"fake": FakeProvider, "ollama": OllamaProvider}[cfg.kind](
        cfg, clock)
