"""Measures top_k on real memory. Not a test: needs about 4 GB RAM.
Usage: python3 bench_ch07_topk.py"""
import os
import time

import numpy as np

from ch07_topk import top_k

ROWS, SIZE = 1_000_000, 768
rng = np.random.default_rng(1)
vectors = np.empty((ROWS, SIZE), dtype=np.float32)
for start in range(0, ROWS, 100_000):
    vectors[start:start + 100_000] = rng.standard_normal(
        (100_000, SIZE), dtype=np.float32)
query = rng.standard_normal(SIZE, dtype=np.float32)
print(f"{ROWS:,} vectors x {SIZE} numbers = "
      f"{vectors.nbytes / 1e9:.2f} GB, {os.cpu_count()} CPU cores")


def best_of(action, tries: int = 5) -> float:
    times = []
    for _ in range(tries):
        begin = time.perf_counter()
        action()
        times.append(time.perf_counter() - begin)
    return min(times)


scan = best_of(lambda: top_k(vectors, query, 10))
print(f"scan with top 10:              {scan * 1000:>6.0f} ms")
scores = vectors @ query
part = best_of(lambda: np.argpartition(scores, -10)[-10:])
full = best_of(lambda: np.argsort(scores)[-10:])
print(f"only pick 10: argpartition     {part * 1000:>6.0f} ms")
print(f"only pick 10: full sort        {full * 1000:>6.0f} ms")
batch = rng.standard_normal((SIZE, 64), dtype=np.float32)
many = best_of(lambda: vectors @ batch, 3)
print(f"64 questions in one step:      {many * 1000:>6.0f} ms, "
      f"{many * 1000 / 64:.0f} ms each")
