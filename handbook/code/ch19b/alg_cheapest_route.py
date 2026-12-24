"""The cheapest route with a limited number of changes."""
from math import inf


# [region solution]
def cheapest_route(legs: list[tuple[str, str, int]], start: str, goal: str,
                   max_changes: int) -> int | None:
    """A leg is (from, to, price in euros)."""
    best = {start: 0}                    # cheapest price with 0 legs
    for _ in range(max_changes + 1):     # n changes means n + 1 legs
        longer = dict(best)
        for origin, target, price in legs:
            if origin in best:           # read the old round only
                total = best[origin] + price
                longer[target] = min(longer.get(target, inf), total)
        best = longer
    return best.get(goal)
# [end solution]
