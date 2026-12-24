"""The median of a stream, with two heaps."""
import heapq


# [region solution]
class RunningMedian:
    def __init__(self) -> None:
        self._low: list[float] = []      # smaller half, stored as negative
        self._high: list[float] = []     # larger half

    def add(self, value: float) -> None:
        heapq.heappush(self._low, -value)
        heapq.heappush(self._high, -heapq.heappop(self._low))
        if len(self._high) > len(self._low):
            heapq.heappush(self._low, -heapq.heappop(self._high))

    def median(self) -> float:
        if not self._low:
            raise ValueError("no values yet")
        if len(self._low) > len(self._high):
            return -self._low[0]
        return (self._high[0] - self._low[0]) / 2
# [end solution]
