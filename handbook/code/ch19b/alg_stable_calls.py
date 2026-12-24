"""The longest run of calls with only a few failures."""
from collections import deque
from collections.abc import Iterable


# [region solution]
def longest_run(codes: list[int], allowed: int) -> tuple[int, int]:
    """Return (start, length). The first run wins if two are equal."""
    if allowed < 0:
        raise ValueError("allowed must be 0 or more")
    best = (0, 0)
    start = failures = 0
    for end, code in enumerate(codes):
        if code >= 500:
            failures += 1
        while failures > allowed:        # shrink until the rule is true
            if codes[start] >= 500:
                failures -= 1
            start += 1
        length = end - start + 1
        if length > best[1]:
            best = (start, length)
    return best
# [end solution]


# [region stream]
def longest_run_stream(codes: Iterable[int], allowed: int
                       ) -> tuple[int, int]:
    if allowed < 0:
        raise ValueError("allowed must be 0 or more")
    best = (0, 0)
    failed_at = deque([-1])              # [0] is just before the window
    for i, code in enumerate(codes):
        if code >= 500:
            failed_at.append(i)
            if len(failed_at) > allowed + 1:
                failed_at.popleft()
        length = i - failed_at[0]
        if length > best[1]:
            best = (failed_at[0] + 1, length)
    return best
# [end stream]
