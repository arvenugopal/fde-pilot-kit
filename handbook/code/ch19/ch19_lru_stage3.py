"""LRU cache, stage 3: the limit is a number of bytes."""
import heapq
import math
import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class Entry:
    value: bytes
    expires_at: float
    size: int


def item_size(key: str, value: bytes) -> int:
    return len(key.encode("utf-8")) + len(value)


class LRUCache:
    def __init__(self, max_bytes: int,
                 clock: Callable[[], float] = time.monotonic) -> None:
        if max_bytes < 1:
            raise ValueError("max_bytes must be at least 1")
        self._max_bytes = max_bytes
        self._used = 0
        self._clock = clock
        self._data: OrderedDict[str, Entry] = OrderedDict()
        self._expiry: list[tuple[float, str]] = []

    def get(self, key: str) -> bytes | None:
        self._drop_expired(self._clock())
        if key not in self._data:
            return None
        self._data.move_to_end(key)
        return self._data[key].value

    # [region put]
    def put(self, key: str, value: bytes,
            ttl: float | None = None) -> bool:
        """Store the item. False if it can never fit."""
        if ttl is not None and ttl <= 0:
            raise ValueError("ttl must be positive")
        size = item_size(key, value)
        now = self._clock()
        self._drop_expired(now)
        self._remove(key)                      # the old value, if any
        if size > self._max_bytes:
            return False
        while self._used + size > self._max_bytes:
            self._remove(next(iter(self._data)))       # the oldest
        expires_at = math.inf if ttl is None else now + ttl
        self._data[key] = Entry(value, expires_at, size)
        self._used += size
        if ttl is not None:
            heapq.heappush(self._expiry, (expires_at, key))
        return True

    def _remove(self, key: str) -> None:
        """The only place where an item leaves the cache."""
        entry = self._data.pop(key, None)
        if entry is not None:
            self._used -= entry.size
    # [end put]

    def _drop_expired(self, now: float) -> None:
        while self._expiry and self._expiry[0][0] <= now:
            _, key = heapq.heappop(self._expiry)
            entry = self._data.get(key)
            if entry is not None and entry.expires_at <= now:
                self._remove(key)

    def __len__(self) -> int:
        return len(self._data)
