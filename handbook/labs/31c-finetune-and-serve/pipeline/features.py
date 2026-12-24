"""Words to numbers: a bag of words.

A real LLM uses a tokenizer and learned embeddings. We count words.
It is simple, fast and enough to show how tuning works.
"""

from __future__ import annotations

import re

import numpy as np

TOKEN = re.compile(r"\[[a-z]+\]|[a-z0-9][a-z0-9,']*")


def tokens(text: str) -> list[str]:
    return TOKEN.findall(text.lower())


class Vocab:
    """Words seen in the training split only. Others are ignored."""

    def __init__(self, words: list[str]):
        self.words = list(words)
        self.index = {w: i for i, w in enumerate(self.words)}

    @classmethod
    def build(cls, texts: list[str], min_count: int = 1) -> Vocab:
        counts: dict[str, int] = {}
        for text in texts:
            for tok in tokens(text):
                counts[tok] = counts.get(tok, 0) + 1
        return cls(sorted(w for w, c in counts.items() if c >= min_count))

    def __len__(self) -> int:
        return len(self.words)

    def encode(self, texts: list[str]) -> np.ndarray:
        """Rows of word counts, scaled to length 1."""
        x = np.zeros((len(texts), len(self.words)), dtype=np.float64)
        for row, text in enumerate(texts):
            for tok in tokens(text):
                col = self.index.get(tok)
                if col is not None:
                    x[row, col] += 1.0
        norms = np.linalg.norm(x, axis=1, keepdims=True)
        return x / np.where(norms == 0, 1.0, norms)
