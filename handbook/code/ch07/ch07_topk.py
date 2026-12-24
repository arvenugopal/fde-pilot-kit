"""Exact top-k search over many vectors, one block at a time."""
import numpy as np


# [region topk]
def top_k(vectors: np.ndarray, query: np.ndarray, k: int,
          block_rows: int = 200_000) -> tuple[np.ndarray, np.ndarray]:
    """Rows and scores of the k largest dot products, best first.
    `vectors` can be a memory-mapped file larger than the RAM."""
    if k <= 0:
        raise ValueError("k must be at least 1")
    query = np.asarray(query, dtype=np.float32)   # float64: 2x memory
    rows = np.empty(0, dtype=np.int64)
    scores = np.empty(0, dtype=np.float32)
    for start in range(0, len(vectors), block_rows):
        block = np.asarray(vectors[start:start + block_rows]) @ query
        if len(block) > k:                   # find k best, unsorted
            best = np.argpartition(block, -k)[-k:]
        else:
            best = np.arange(len(block))
        rows = np.concatenate([rows, best + start])
        scores = np.concatenate([scores, block[best]])
        order = np.lexsort((rows, -scores))[:k]
        rows, scores = rows[order], scores[order]
    return rows, scores


def normalize(vectors: np.ndarray) -> np.ndarray:
    """Length 1 for every row. Then dot product = cosine."""
    length = np.linalg.norm(vectors, axis=-1, keepdims=True)
    return vectors / np.maximum(length, 1e-12)
# [end topk]
