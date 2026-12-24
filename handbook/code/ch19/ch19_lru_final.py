"""LRU cache, final version: TTL, bytes, thread safety, statistics."""
import heapq
import math
import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass, replace


@dataclass
class Entry:
    value: bytes
    expires_at: float
    size: int


def item_size(key: str, value: bytes) -> int:
    return len(key.encode("utf-8")) + len(value)


# [region stats]
@dataclass
class Stats:
    hits: int = 0
    misses: int = 0
    evictions: int = 0       # pushed out because space was needed
    expirations: int = 0     # removed because the TTL was over
    used_bytes: int = 0

    @property
    def hit_rate(self) -> float:
        reads = self.hits + self.misses
        return self.hits / reads if reads else 0.0
# [end stats]


class LRUCache:
    def __init__(self, max_bytes: int,
                 clock: Callable[[], float] = time.monotonic) -> None:
        if max_bytes < 1:
            raise ValueError("max_bytes must be at least 1")
        self._max_bytes = max_bytes
        self._clock = clock
        self._data: OrderedDict[str, Entry] = OrderedDict()
        self._expiry: list[tuple[float, str]] = []
        self._stats = Stats()
        self._lock = threading.Lock()

    # [region get]
    def get(self, key: str) -> bytes | None:
        with self._lock:
            self._drop_expired(self._clock())
            entry = self._data.get(key)
            if entry is None:
                self._stats.misses += 1
                return None
            self._data.move_to_end(key)
            self._stats.hits += 1
            return entry.value
    # [end get]

    def put(self, key: str, value: bytes,
            ttl: float | None = None) -> bool:
        if ttl is not None and ttl <= 0:
            raise ValueError("ttl must be positive")
        size = item_size(key, value)
        with self._lock:
            now = self._clock()
            self._drop_expired(now)
            self._remove(key)
            if size > self._max_bytes:
                return False
            while self._stats.used_bytes + size > self._max_bytes:
                self._remove(next(iter(self._data)))
                self._stats.evictions += 1
            expires_at = math.inf if ttl is None else now + ttl
            self._data[key] = Entry(value, expires_at, size)
            self._stats.used_bytes += size
            if ttl is not None:
                heapq.heappush(self._expiry, (expires_at, key))
                self._shrink_heap()
            return True

    # [region snapshot]
    def stats(self) -> Stats:
        with self._lock:
            self._drop_expired(self._clock())
            return replace(self._stats)       # a copy, not the original
    # [end snapshot]

    # The methods below expect that the caller holds the lock.

    def _remove(self, key: str) -> None:
        entry = self._data.pop(key, None)
        if entry is not None:
            self._stats.used_bytes -= entry.size

    def _drop_expired(self, now: float) -> None:
        while self._expiry and self._expiry[0][0] <= now:
            _, key = heapq.heappop(self._expiry)
            entry = self._data.get(key)
            if entry is not None and entry.expires_at <= now:
                self._remove(key)
                self._stats.expirations += 1

    # [region shrink]
    def _shrink_heap(self) -> None:
        """Rebuild the heap when most of its items are old news."""
        if len(self._expiry) > 2 * len(self._data) + 16:
            self._expiry = [(e.expires_at, k) for k, e
                            in self._data.items()
                            if e.expires_at < math.inf]
            heapq.heapify(self._expiry)
    # [end shrink]
