"""Reciprocal rank fusion: join result lists by rank, not by score."""
from collections import defaultdict
from collections.abc import Hashable, Sequence


# [region rrf]
def rrf[T: Hashable](rankings: Sequence[Sequence[T]], k: int = 60
                     ) -> list[tuple[T, float]]:
    scores: dict[T, float] = defaultdict(float)
    for ranking in rankings:
        for rank, item in enumerate(dict.fromkeys(ranking), start=1):
            scores[item] += 1 / (k + rank)
    # sorted() is stable: ties keep the order of the first list.
    return sorted(scores.items(), key=lambda pair: -pair[1])
# [end rrf]
