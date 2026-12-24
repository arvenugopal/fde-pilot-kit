"""Key-value store, stage 4: read a value as it was in the past."""
import bisect
from collections import defaultdict


# [region history]
class HistoryStore:
    """Every write is kept. Writes may arrive in any time order."""

    def __init__(self) -> None:
        self._times: defaultdict[str, list[int]] = defaultdict(list)
        self._values: defaultdict[str, list[str | None]] = (
            defaultdict(list))

    def set(self, key: str, value: str | None, at: int) -> None:
        """A value of None means: deleted at this time."""
        place = bisect.bisect_right(self._times[key], at)
        self._times[key].insert(place, at)
        self._values[key].insert(place, value)

    def get(self, key: str, at: int) -> str | None:
        """The value after the last write with time <= `at`."""
        if key not in self._times:
            return None
        place = bisect.bisect_right(self._times[key], at)
        return self._values[key][place - 1] if place > 0 else None
# [end history]
