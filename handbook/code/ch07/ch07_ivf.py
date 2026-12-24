"""A small IVF index: group the vectors, search only near groups."""
import numpy as np

from ch07_topk import normalize, top_k


# [region ivf]
class IVF:
    def __init__(self, vectors: np.ndarray, lists: int,
                 rounds: int = 10, seed: int = 0):
        """k-means: move each centre to the middle of its vectors."""
        rng = np.random.default_rng(seed)
        self.vectors = vectors
        start = rng.choice(len(vectors), lists, replace=False)
        self.centres = vectors[start].copy()
        for _ in range(rounds):
            nearest = np.argmax(vectors @ self.centres.T, axis=1)
            for c in range(lists):
                members = vectors[nearest == c]
                if len(members):
                    self.centres[c] = normalize(members.mean(axis=0))
        nearest = np.argmax(vectors @ self.centres.T, axis=1)
        self.lists = [np.flatnonzero(nearest == c)
                      for c in range(lists)]

    def search(self, query: np.ndarray, k: int, probes: int
               ) -> tuple[np.ndarray, int]:
        """Best rows, and how many vectors we had to look at."""
        near, _ = top_k(self.centres, query, probes)
        rows = np.concatenate([self.lists[c] for c in near])
        best, _ = top_k(self.vectors[rows], query, k)
        return rows[best], len(rows)
# [end ivf]


def measure(grouped: bool, probes: tuple[int, ...]
            ) -> list[tuple[float, float]]:
    """Share of vectors read and recall@10, for 200 questions."""
    rng = np.random.default_rng(7)
    topics = rng.normal(size=(400, 64)) if grouped else np.zeros((400, 64))

    def draw(count: int) -> np.ndarray:
        noise = 1.2 * rng.normal(size=(count, 64))
        rows = topics[rng.integers(400, size=count)]
        return normalize(rows + noise).astype(np.float32)
    vectors, queries = draw(100_000), draw(200)
    index = IVF(vectors, lists=256)
    truth = [set(top_k(vectors, q, 10)[0]) for q in queries]
    result = []
    for number in probes:
        found, read = 0, 0
        for query, good in zip(queries, truth):
            rows, seen = index.search(query, 10, number)
            found += len(good & set(rows))
            read += seen
        result.append((read / len(queries) / len(vectors),
                       found / 10 / len(queries)))
    return result


if __name__ == "__main__":
    probes = (1, 4, 8, 16, 32, 256)
    print("100,000 invented vectors, 64 numbers each, 256 groups")
    print(f"{'':>30}{'recall@10':>14}{'recall@10':>12}")
    print(f"{'groups searched':>16}{'vectors read':>14}"
          f"{'clear groups':>14}{'no groups':>12}")
    for number, (read, recall), (_, plain) in zip(
            probes, measure(True, probes), measure(False, probes)):
        print(f"{number:>16}{read:>14.1%}{recall:>14.1%}{plain:>12.1%}")
