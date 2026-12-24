"""The fewest packs for an exact quantity."""
from math import inf


# [region solution]
def fewest_packs(sizes: list[int], quantity: int) -> list[int] | None:
    if quantity < 0 or any(size <= 0 for size in sizes):
        raise ValueError("sizes must be above 0, quantity 0 or more")
    best: list[float] = [0] + [inf] * quantity    # best[q]: packs for q
    last = [0] * (quantity + 1)                   # last[q]: last pack used
    for q in range(1, quantity + 1):
        for size in sizes:
            if size <= q and best[q - size] + 1 < best[q]:
                best[q] = best[q - size] + 1
                last[q] = size
    if best[quantity] == inf:
        return None
    packs = []
    while quantity > 0:                           # read the choices back
        packs.append(last[quantity])
        quantity -= last[quantity]
    return sorted(packs, reverse=True)
# [end solution]


# [region atleast]
def smallest_total(sizes: list[int], quantity: int) -> int:
    """The smallest total we can pack that is at least `quantity`."""
    top = quantity + min(sizes) - 1               # never need more
    possible = [True] + [False] * top
    for q in range(1, top + 1):
        possible[q] = any(size <= q and possible[q - size]
                          for size in sizes)
    return next(q for q in range(quantity, top + 1) if possible[q])
# [end atleast]
