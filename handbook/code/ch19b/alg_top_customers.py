"""Top customers from a stream, and one log from many servers."""
import heapq
from collections import defaultdict
from collections.abc import Iterable, Iterator


# [region solution]
def top_customers(orders: Iterable[tuple[str, int]], k: int
                  ) -> list[tuple[str, int]]:
    """Largest total first. Same total: by name. Amounts in cents."""
    totals: dict[str, int] = defaultdict(int)
    for customer, cents in orders:
        totals[customer] += cents
    return heapq.nsmallest(k, totals.items(),
                           key=lambda item: (-item[1], item[0]))
# [end solution]


def merge_logs(logs: list[Iterable[tuple[int, str]]]
               ) -> Iterator[tuple[int, str]]:
    """Events are (time, text). Same time: the first log first."""
    return heapq.merge(*logs, key=lambda event: event[0])
