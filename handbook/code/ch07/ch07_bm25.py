"""BM25 keyword search from scratch, with an inverted index."""
import heapq
import math
from collections import Counter, defaultdict

from ch07_words import variants, words


# [region bm25]
class BM25:
    def __init__(self, texts: list[str], k1: float = 1.2,
                 b: float = 0.75, add_variants: bool = True):
        self.k1, self.b, self.more = k1, b, add_variants
        plain = [words(t) for t in texts]
        self.known = {w for doc in plain for w in doc if w.isalpha()}
        docs = [self._expand(doc) for doc in plain]
        self.length = [len(d) for d in docs]
        self.average = sum(self.length) / len(docs) if docs else 0.0
        # word -> list of (row, how often the word is in this text)
        self.postings: dict[str, list[tuple[int, int]]] = (
            defaultdict(list))
        for row, doc in enumerate(docs):
            for word, count in Counter(doc).items():
                self.postings[word].append((row, count))

    def _expand(self, terms: list[str]) -> list[str]:
        if not self.more:
            return terms
        return terms + [v for w in terms
                        for v in variants(w, self.known)]

    def idf(self, word: str) -> float:
        """Rare words count more."""
        n = len(self.postings.get(word, ()))
        return math.log(1 + (len(self.length) - n + 0.5) / (n + 0.5))

    def scores(self, query: str) -> dict[int, float]:
        result: dict[int, float] = defaultdict(float)
        for word in set(self._expand(words(query))):
            idf = self.idf(word)
            for row, count in self.postings.get(word, ()):
                long = self.length[row] / self.average
                limit = self.k1 * (1 - self.b + self.b * long)
                result[row] += (idf * count * (self.k1 + 1)
                                / (count + limit))
        return result

    def search(self, query: str, k: int,
               allowed: set[int] | None = None) -> list[int]:
        found = [(-score, row) for row, score
                 in self.scores(query).items()
                 if allowed is None or row in allowed]
        return [row for _, row in heapq.nsmallest(k, found)]
# [end bm25]
