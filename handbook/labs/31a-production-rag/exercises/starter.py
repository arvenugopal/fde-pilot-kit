"""Production RAG track: six exercises. Fill in each TODO.

Test: python3 -m pytest handbook/labs/31a-production-rag/exercises
The tests fail with NotImplementedError until you finish a TODO.
"""

from __future__ import annotations

import re  # noqa: F401  (you will need it)


# Lab 1 ------------------------------------------------------------------
def chunk_words(words: list[str], size: int, overlap: int) -> list[list[str]]:
    """Cut words into windows of `size`. Each window starts with the last
    `overlap` words of the one before. The last window ends at the end."""
    # TODO: step = size - overlap; take words[i:i + size] for each
    # start i in range(0, max(len(words) - overlap, 1), step)
    raise NotImplementedError("Lab 1: cut words into windows")


# Lab 2 ------------------------------------------------------------------
def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[str]:
    """Reciprocal rank fusion. Ties are broken by id, A to Z."""
    # TODO: add 1 / (k + rank) points per list (rank starts at 1),
    # sort by points high to low, then by id
    raise NotImplementedError("Lab 2: reciprocal rank fusion")


# Lab 3 ------------------------------------------------------------------
def check_citations(answer: str, n_sources: int) -> bool:
    """True if every sentence has at least one [n] and 1 <= n <= n_sources."""
    # TODO: split into sentences, find [n] with re.findall,
    # check that each n is between 1 and n_sources
    raise NotImplementedError("Lab 3: check the citations")


# Lab 4 ------------------------------------------------------------------
def mask_pii(text: str) -> str:
    """Replace emails with [EMAIL], MyKad numbers (900101-14-5678) with
    [NRIC] and phone numbers (+60 3-2788 1234) with [PHONE]."""
    # TODO: use re.sub three times: email first, then NRIC, then phone
    raise NotImplementedError("Lab 4: mask personal data")


# Lab 5 ------------------------------------------------------------------
def recall_at_k(results: list[list[str]], gold: list[list[str]],
                k: int) -> float:
    """Share of questions with at least one gold id in their first k."""
    # TODO: count questions where set(got[:k]) & set(want) is not
    # empty, divide by the number of questions
    raise NotImplementedError("Lab 5: recall at k")


# Lab 6 ------------------------------------------------------------------
class TokenBucket:
    """Allow `capacity` requests at once, refill `rate` tokens a second."""

    def __init__(self, capacity: int, rate: float, clock) -> None:
        self.capacity, self.rate, self.clock = capacity, rate, clock
        self.tokens = float(capacity)
        self.stamp = clock()

    def allow(self) -> bool:
        # TODO: add (now - stamp) * rate tokens, cap at capacity, then
        # take one token if there is one
        raise NotImplementedError("Lab 6: token bucket")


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
