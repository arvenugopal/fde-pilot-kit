"""A stand-in for an embedding model. It knows spelling, not meaning."""
import zlib
from collections import Counter

import numpy as np

from ch07_words import words


# [region standin]
class SpellingVectors:
    """Counts pieces of 3 to 5 letters and hashes them to numbers."""

    def __init__(self, texts: list[str], size: int = 4096):
        self.size = size
        seen = Counter(p for t in texts for p in set(self._pieces(t)))
        self.weight = {p: np.log((1 + len(texts)) / (1 + n)) + 1
                       for p, n in seen.items()}
        self.rare = np.log(1 + len(texts)) + 1
        self.matrix = np.array([self.embed(t) for t in texts],
                               dtype=np.float32).reshape(-1, size)

    @staticmethod
    def _pieces(text: str) -> list[str]:
        return [w[i:i + n] for w in (f" {x} " for x in words(text))
                for n in (3, 4, 5) for i in range(len(w) - n + 1)]

    def embed(self, text: str) -> np.ndarray:
        vector = np.zeros(self.size, dtype=np.float32)
        for piece, count in Counter(self._pieces(text)).items():
            code = zlib.crc32(piece.encode())
            sign = 1 if code & 1 else -1
            vector[(code >> 1) % self.size] += (
                sign * (1 + np.log(count))
                * self.weight.get(piece, self.rare))
        length = np.linalg.norm(vector)
        return vector / length if length else vector

    def search(self, query: str, k: int,
               allowed: set[int] | None = None) -> list[int]:
        scores = self.matrix @ self.embed(query)
        order = np.argsort(-scores, kind="stable")
        return [int(r) for r in order if scores[r] > 0
                and (allowed is None or int(r) in allowed)][:k]
# [end standin]
