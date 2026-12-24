"""LRU cache, stage 2: time to live (TTL)."""
import heapq
import math
import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class Entry:
    value: object
    expires_at: float                 # math.inf means "never"


class LRUCache:
    def __init__(self, capacity: int,
                 clock: Callable[[], float] = time.monotonic) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self._capacity = capacity
        self._clock = clock
        self._data: OrderedDict[str, Entry] = OrderedDict()
        self._expiry: list[tuple[float, str]] = []    # a heap

    def get(self, key: str, default: object = None) -> object:
        self._drop_expired(self._clock())
        if key not in self._data:
            return default
        self._data.move_to_end(key)
        return self._data[key].value

    # [region stage2]
    def put(self, key: str, value: object,
            ttl: float | None = None) -> None:
        if ttl is not None and ttl <= 0:
            raise ValueError("ttl must be positive")
        now = self._clock()
        self._drop_expired(now)
        expires_at = math.inf if ttl is None else now + ttl
        self._data[key] = Entry(value, expires_at)
        self._data.move_to_end(key)
        if ttl is not None:
            heapq.heappush(self._expiry, (expires_at, key))
        if len(self._data) > self._capacity:
            self._data.popitem(last=False)

    def _drop_expired(self, now: float) -> None:
        while self._expiry and self._expiry[0][0] <= now:
            _, key = heapq.heappop(self._expiry)
            entry = self._data.get(key)
            # The heap item may be old news. The dict is the truth.
            if entry is not None and entry.expires_at <= now:
                del self._data[key]
    # [end stage2]

    def __len__(self) -> int:
        return len(self._data)
