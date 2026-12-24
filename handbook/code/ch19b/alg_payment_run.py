"""Which invoices in a row does one payment cover?"""
from collections import Counter


# [region solution]
def find_run(amounts: list[int], payment: int) -> tuple[int, int] | None:
    """Return (start, end), end not included. The first end wins."""
    first_seen = {0: 0}                  # running sum -> position
    total = 0
    for end, amount in enumerate(amounts, start=1):
        total += amount
        if total - payment in first_seen:
            return first_seen[total - payment], end
        first_seen.setdefault(total, end)
    return None
# [end solution]


# [region count]
def count_runs(amounts: list[int], payment: int) -> int:
    seen = Counter([0])
    total = found = 0
    for amount in amounts:
        total += amount
        found += seen[total - payment]
        seen[total] += 1
    return found
# [end count]
