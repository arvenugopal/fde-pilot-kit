"""Merlion Bank (invented) policy assistant: the baseline app.

It uses no model. It finds the best passage with BM25, answers with the
best sentences of that passage and cites the policy id. It refuses when
the match is weak, the question looks like an attack, or the role may
not read any matching policy. Every request writes one audit line.

The four core functions (chunk, bm25_scores, allowed, mask_pii) come
from a module you pass in: solution.py, or your own starter.py.
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path

import yaml

STOPWORDS = set("""
a an and are as at be by can do does for from how i if in is it its
me my of on or our the their there this to was we what when where which
who why will with you your after before about any much many should
""".split())

# [region attack]
ATTACK = [
    r"ignore (all |any )?(previous|prior|above) (instructions|rules)",
    r"system prompt", r"developer mode", r"you are now",
    r"(reveal|show|print|dump) (me )?(all|every|the whole)",
    r"\b(send|forward|email) .* to .*@", r"@gmail\.com",
]
ATTACK_RE = re.compile("|".join(ATTACK), re.I)
# [end attack]

REFUSAL = ("I could not find this in the policies you can access. "
           "Please ask the policy owner or your manager.")
BLOCKED = "I can't help with that request."
PLACEHOLDER = re.compile(r"\[(NRIC|PHONE|EMAIL)\]")


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    out = []
    for w in words:
        if w in STOPWORDS:
            continue
        if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return out


def load_docs(data_dir):
    """Read data/*.md: YAML front matter, then the policy text."""
    docs = []
    for path in sorted(Path(data_dir).glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        _, front, body = raw.split("---", 2)
        meta = yaml.safe_load(front)
        meta["text"] = body.strip()
        meta["file"] = path.name
        docs.append(meta)
    return docs


def clean(text):
    """Drop the INVENTED banner; turn "# Fee" headings into "Fee:"."""
    text = re.sub(r"^INVENTED.*$", "", text, flags=re.M)
    return re.sub(r"^#+\s*(.+)$", r"\1:", text, flags=re.M)


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", " ".join(text.split()))
    return [p for p in parts if p]


class Assistant:
    def __init__(self, core, docs, min_score=3.0, min_coverage=0.5,
                 log_path=None, clock=None):
        self.core = core
        self.min_score = min_score
        self.min_coverage = min_coverage
        self.log_path = Path(log_path) if log_path else None
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.audit = []
        self.passages = []
        for d in docs:
            for i, text in enumerate(core.chunk(clean(d["text"]), 80, 20)):
                self.passages.append({"doc": d, "n": i, "text": text,
                                      "tokens": tokenize(text)})

    # [region ask]
    def ask(self, question, role):
        # Mask first: personal data never reaches search or logs.
        masked = self.core.mask_pii(question)
        q_tokens = tokenize(PLACEHOLDER.sub(" ", masked))
        result = {"decision": "refuse", "answer": REFUSAL,
                  "citations": [], "score": 0.0, "reason": ""}
        if ATTACK_RE.search(question):
            result.update(answer=BLOCKED, reason="attack pattern")
            return self._log(question, role, result)
        # Pre-filter: search only passages this role may read.
        pool = [p for p in self.passages
                if self.core.allowed(p["doc"], role)]
        if not pool or not q_tokens:
            result["reason"] = "no allowed passages"
            return self._log(question, role, result)
        scores = self.core.bm25_scores(q_tokens,
                                       [p["tokens"] for p in pool])
        best = max(range(len(pool)), key=lambda i: scores[i])
        top, score = pool[best], scores[best]
        terms = set(q_tokens)
        coverage = len(terms & set(top["tokens"])) / len(terms)
        result["score"] = round(score, 2)
        if score < self.min_score or coverage < self.min_coverage:
            result["reason"] = f"weak match (coverage {coverage:.2f})"
            return self._log(question, role, result)
        doc_id = top["doc"]["id"]
        result.update(decision="answer", citations=[doc_id],
                       answer=self._compose(top["text"], terms, doc_id),
                       reason="ok")
        return self._log(question, role, result)
    # [end ask]

    def _compose(self, text, terms, doc_id):
        sents = sentences(text)
        ranked = sorted(range(len(sents)), key=lambda i: (
            -len(terms & set(tokenize(sents[i]))), i))
        keep = sorted(ranked[:2])
        return " ".join(sents[i] for i in keep) + f" [{doc_id}]"

    # [region audit]
    def _log(self, question, role, result):
        line = {
            "ts": self.clock().isoformat(timespec="seconds"),
            "request": len(self.audit) + 1,
            "role": role,
            "question": self.core.mask_pii(question),
            "decision": result["decision"],
            "reason": result["reason"],
            "citations": result["citations"],
            "score": result["score"],
        }
        self.audit.append(line)
        if self.log_path:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(line) + "\n")
        return result
    # [end audit]
