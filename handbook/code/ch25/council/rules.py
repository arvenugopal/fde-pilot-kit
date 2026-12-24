"""The rule book: one chunk is one section. Search is plain BM25."""
from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

STOP = set("a an and are at be by do for from how i if in is it many may "
           "must my need needs of on one or our the to we what when which "
           "with you your can have".split())


@dataclass(frozen=True)
class Rule:
    rule_id: str
    title: str
    text: str


def words(text: str) -> list[str]:
    found = re.findall(r"\w+", text.casefold())
    return [w.rstrip("s") if len(w) > 3 else w
            for w in found if w not in STOP]


# [region book]
class RuleBook:
    def __init__(self, text: str) -> None:
        parts = re.split(r"^## (S\d+) (.+)$", text, flags=re.M)[1:]
        self.rules = {
            parts[i]: Rule(parts[i], parts[i + 1].strip(),
                           " ".join(parts[i + 2].split()))
            for i in range(0, len(parts), 3)}
        self.version = hashlib.sha256(text.encode()).hexdigest()[:12]
        self._bags = {rule_id: Counter(words(f"{r.title} {r.text}"))
                      for rule_id, r in self.rules.items()}

    @classmethod
    def load(cls, path: Path) -> RuleBook:
        return cls(path.read_text("utf-8"))

    def search(self, query: str, k: int = 3) -> list[Rule]:
        """BM25 over sections. No shared word means no result."""
        n = len(self._bags)
        average = sum(b.total() for b in self._bags.values()) / max(1, n)
        scores: dict[str, float] = {}
        for word in set(words(query)):
            df = sum(word in bag for bag in self._bags.values())
            idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
            for rule_id, bag in self._bags.items():
                if tf := bag[word]:
                    size = 0.25 + 0.75 * bag.total() / average
                    part = idf * tf * 2.5 / (tf + 1.5 * size)
                    scores[rule_id] = scores.get(rule_id, 0) + part
        best = sorted(scores, key=lambda r: (-scores[r], int(r[1:])))
        return [self.rules[rule_id] for rule_id in best[:k]]
# [end book]
