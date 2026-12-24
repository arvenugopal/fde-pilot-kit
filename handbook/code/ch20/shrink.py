"""Make a failing input as small as possible."""
from collections.abc import Callable


# [region shrink]
def shrink(lines: list, fails: Callable[[list], bool]) -> list:
    """Remove lines as long as the input still fails."""
    assert fails(lines), "start with an input that really fails"
    size = len(lines) // 2
    while size > 0:
        start = 0
        while start < len(lines):
            smaller = lines[:start] + lines[start + size:]
            if smaller and fails(smaller):
                lines = smaller      # these lines were not needed
            else:
                start += size        # they were needed, keep them
        size //= 2
    return lines
# [end shrink]
