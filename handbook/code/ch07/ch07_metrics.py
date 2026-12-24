"""Retrieval metrics. `ranked` is the result list, best first."""
import math
from collections.abc import Sequence


# [region metrics]
def recall_at_k(ranked: Sequence[str], good: set[str], k: int) -> float:
    """Which share of the good chunks is in the first k?"""
    if not good:
        raise ValueError("a question without good chunks has no recall")
    return len(good & set(ranked[:k])) / len(good)


def reciprocal_rank(ranked: Sequence[str], good: set[str]) -> float:
    """1 for a first good result on rank 1, 1/2 for rank 2, ..."""
    for rank, item in enumerate(ranked, start=1):
        if item in good:
            return 1 / rank
    return 0.0


def ndcg_at_k(ranked: Sequence[str], grades: dict[str, float], k: int
              ) -> float:
    """Counts order and grade: a very good chunk should come first.
    `ranked` must not contain the same chunk twice."""
    def dcg(values: Sequence[float]) -> float:
        return sum(v / math.log2(pos + 1)
                   for pos, v in enumerate(values, start=1))
    best = dcg(sorted(grades.values(), reverse=True)[:k])
    if best == 0:
        raise ValueError("no chunk has a grade above 0")
    return dcg([grades.get(item, 0.0) for item in ranked[:k]]) / best
# [end metrics]


if __name__ == "__main__":
    ranked = ["c4", "c1", "c9", "c2", "c7"]
    grades = {"c1": 2, "c2": 1, "c3": 1}
    good = set(grades)
    print("results in order :", " ".join(ranked))
    print("good chunks      : c1 (very good), c2, c3 (good)")
    print(f"recall@3         : {recall_at_k(ranked, good, 3):.2f}")
    print(f"recall@5         : {recall_at_k(ranked, good, 5):.2f}")
    print(f"reciprocal rank  : {reciprocal_rank(ranked, good):.2f}")
    print(f"nDCG@5           : {ndcg_at_k(ranked, grades, 5):.2f}")
    better = ["c1", "c2", "c4", "c9", "c7"]
    print("after reranking  :", " ".join(better))
    print(f"recall@5         : {recall_at_k(better, good, 5):.2f}")
    print(f"reciprocal rank  : {reciprocal_rank(better, good):.2f}")
    print(f"nDCG@5           : {ndcg_at_k(better, grades, 5):.2f}")
