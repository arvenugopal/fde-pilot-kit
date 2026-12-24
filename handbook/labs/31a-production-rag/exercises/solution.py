"""Production RAG track: the six exercises, solved.

Run:  python3 handbook/labs/31a-production-rag/exercises/solution.py
Test: LAB=solution python3 -m pytest handbook/labs/31a-production-rag
"""

from __future__ import annotations

import re


# Lab 1 ------------------------------------------------------------------
def chunk_words(words: list[str], size: int, overlap: int) -> list[list[str]]:
    """Cut words into windows of `size`. Each window starts with the last
    `overlap` words of the one before. The last window ends at the end."""
    if not 0 <= overlap < size:
        raise ValueError("need 0 <= overlap < size")
    step = size - overlap
    return [words[i:i + size]
            for i in range(0, max(len(words) - overlap, 1), step)]


# Lab 2 ------------------------------------------------------------------
def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[str]:
    """Reciprocal rank fusion. Ties are broken by id, A to Z."""
    points: dict[str, float] = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            points[item] = points.get(item, 0.0) + 1.0 / (k + rank)
    return [item for item, _ in sorted(points.items(),
                                       key=lambda p: (-p[1], p[0]))]


# Lab 3 ------------------------------------------------------------------
def check_citations(answer: str, n_sources: int) -> bool:
    """True if every sentence has at least one [n] and 1 <= n <= n_sources."""
    parts = re.split(r"(?<=[.!?\]])\s+(?!\[)", answer.strip())
    sentences = [s for s in parts if s]
    if not sentences:
        return False
    for sentence in sentences:
        numbers = [int(n) for n in re.findall(r"\[(\d+)\]", sentence)]
        if not numbers or any(not 1 <= n <= n_sources for n in numbers):
            return False
    return True


# Lab 4 ------------------------------------------------------------------
def mask_pii(text: str) -> str:
    """Replace emails with [EMAIL], MyKad numbers (900101-14-5678) with
    [NRIC] and phone numbers (+60 3-2788 1234) with [PHONE]."""
    text = re.sub(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", "[EMAIL]", text)
    text = re.sub(r"\b\d{6}-\d{2}-\d{4}\b", "[NRIC]", text)
    text = re.sub(r"\+?\d{1,3}[ -]?\d{1,4}[ -]\d{3,4}[ -]?\d{3,4}",
                  "[PHONE]", text)
    return text


# Lab 5 ------------------------------------------------------------------
def recall_at_k(results: list[list[str]], gold: list[list[str]],
                k: int) -> float:
    """Share of questions with at least one gold id in their first k."""
    if not results:
        return 0.0
    hits = sum(1 for got, want in zip(results, gold)
               if set(got[:k]) & set(want))
    return hits / len(results)


# Lab 6 ------------------------------------------------------------------
class TokenBucket:
    """Allow `capacity` requests at once, refill `rate` tokens a second."""

    def __init__(self, capacity: int, rate: float, clock) -> None:
        self.capacity, self.rate, self.clock = capacity, rate, clock
        self.tokens = float(capacity)
        self.stamp = clock()

    def allow(self) -> bool:
        now = self.clock()
        self.tokens = min(self.capacity,
                          self.tokens + (now - self.stamp) * self.rate)
        self.stamp = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False


if __name__ == "__main__":
    words = "one two three four five six seven".split()
    print("1 chunks   :", chunk_words(words, 4, 1))
    print("2 rrf      :", rrf_fuse([["a", "b", "c"], ["c", "b"]]))
    print("3 citations:", check_citations("Fact. [1] Fact two [2].", 2),
          check_citations("Fact without source.", 2))
    print("4 masked   :", mask_pii("Siti, +60 3-2788 1234, "
                                   "siti@kelapa.example, 900101-14-5678"))
    print("5 recall@2 :", recall_at_k([["x", "a"], ["y", "z"]],
                                      [["a"], ["b"]], 2))
    t = [0.0]
    bucket = TokenBucket(2, 1.0, lambda: t[0])
    first = [bucket.allow() for _ in range(3)]
    t[0] = 1.0
    print("6 bucket   :", first, "after 1 s:", bucket.allow())
