"""Lab 2: BM25 + hashed embeddings + reciprocal rank fusion."""

from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass

import numpy as np

from .ingest import Chunk

STOP = set("""a an the and or of to in on at by for with from is are be
was were it this that these those i me my we our you your he she they
what which who whom when where why how do does did can could should
would will may might must shall if then than there here as about any
all per get got need have has had not no yes so up out into over after
before also only very much many please tell""".split())


def tokens(text: str) -> list[str]:
    """Lower case words without stop words. A plural s is cut."""
    out = []
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        if word in STOP:
            continue
        if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        out.append(word)
    return out


class BM25:
    def __init__(self, docs: list[list[str]], k1=1.2, b=0.75) -> None:
        self.k1, self.b = k1, b
        self.tf = [Counter(d) for d in docs]
        self.len = [len(d) for d in docs]
        self.avg = sum(self.len) / max(len(docs), 1)
        df = Counter(t for d in docs for t in set(d))
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5))
                    for t, f in df.items()}

    def score(self, query: list[str], i: int) -> float:
        s, tf, dl = 0.0, self.tf[i], self.len[i]
        for t in query:
            f = tf.get(t, 0)
            if f:
                norm = self.k1 * (1 - self.b + self.b * dl / self.avg)
                s += self.idf[t] * f * (self.k1 + 1) / (f + norm)
        return s


class HashEmbedder:
    """A stand-in for an embedding model. It knows spelling, not meaning.

    Words and letter groups are hashed into a fixed-size vector. We use
    blake2b and not hash(), because hash() changes between runs.
    """

    def __init__(self, dim: int = 512) -> None:
        self.dim = dim

    def _features(self, text: str) -> list[str]:
        feats = []
        for word in tokens(text):
            feats.append("w:" + word)
            padded = f"#{word}#"
            feats += ["c:" + padded[i:i + 3]
                      for i in range(len(padded) - 2)]
        return feats

    def embed(self, text: str) -> np.ndarray:
        vec = np.zeros(self.dim, dtype=np.float32)
        for feat, count in Counter(self._features(text)).items():
            digest = hashlib.blake2b(feat.encode(), digest_size=8).digest()
            index = int.from_bytes(digest[:4], "little") % self.dim
            sign = 1.0 if digest[4] & 1 else -1.0
            vec[index] += sign * (1.0 + math.log(count))
        norm = float(np.linalg.norm(vec))
        return vec / norm if norm else vec


# [region rrf]
def rrf(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Reciprocal rank fusion: each list gives 1 / (k + rank) points."""
    points: dict[str, float] = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            points[item] = points.get(item, 0.0) + 1.0 / (k + rank)
    return sorted(points.items(), key=lambda p: (-p[1], p[0]))
# [end rrf]


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    fused: float
    support: float   # share of question words found in the chunk


def may_read(chunk: Chunk, groups: frozenset[str]) -> bool:
    return bool(chunk.acl & groups)


# [region search]
class HybridIndex:
    def __init__(self, chunks: list[Chunk], dim: int = 512) -> None:
        self.chunks = chunks
        self.words = [tokens(c.text) for c in chunks]
        self.bm25 = BM25(self.words)
        self.embedder = HashEmbedder(dim)
        self.matrix = (np.stack([self.embedder.embed(c.text)
                                 for c in chunks])
                       if chunks else np.zeros((0, dim), np.float32))

    def search(self, question: str, groups: frozenset[str], k: int = 5,
               candidates: int = 20) -> list[Hit]:
        # 1. Access filter BEFORE ranking: forbidden chunks never compete.
        allowed = [i for i, c in enumerate(self.chunks)
                   if may_read(c, groups)]
        if not allowed:
            return []
        q = tokens(question)
        # 2. Keyword ranking (only chunks with a matching word).
        kw = sorted(((self.bm25.score(q, i), i) for i in allowed),
                    key=lambda p: (-p[0], p[1]))
        kw_ids = [self.chunks[i].chunk_id for s, i in kw if s > 0]
        # 3. Vector ranking.
        qv = self.embedder.embed(question)
        sims = self.matrix[allowed] @ qv
        order = np.argsort(-sims, kind="stable")[:candidates]
        vec_ids = [self.chunks[allowed[j]].chunk_id for j in order]
        # 4. Fuse the two rankings and keep the best k.
        by_id = {c.chunk_id: (c, set(w))
                 for c, w in zip(self.chunks, self.words)}
        hits = []
        for chunk_id, fused in rrf([kw_ids[:candidates], vec_ids])[:k]:
            chunk, words = by_id[chunk_id]
            support = len(set(q) & words) / len(set(q)) if q else 0.0
            hits.append(Hit(chunk, round(fused, 5), round(support, 3)))
        return hits
# [end search]
