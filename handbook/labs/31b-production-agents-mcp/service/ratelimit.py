"""A token bucket per API key (the same as in the RAG track)."""

from __future__ import annotations

import threading
import time


# [region bucket]
class TokenBucket:
    """`capacity` requests at once, refilled at `rate` per second."""

    def __init__(self, capacity: int, rate: float, clock=time.monotonic):
        self.capacity, self.rate, self.clock = capacity, rate, clock
        self.tokens = float(capacity)
        self.stamp = clock()

    def allow(self) -> tuple[bool, float]:
        """Return (allowed, seconds to wait before the next token)."""
        now = self.clock()
        self.tokens = min(self.capacity,
                          self.tokens + (now - self.stamp) * self.rate)
        self.stamp = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True, 0.0
        return False, (1 - self.tokens) / self.rate
# [end bucket]


class RateLimiter:
    def __init__(self, per_minute: int, clock=time.monotonic) -> None:
        self.per_minute, self.clock = per_minute, clock
        self.buckets: dict[str, TokenBucket] = {}
        self.lock = threading.Lock()

    def allow(self, key: str) -> tuple[bool, float]:
        with self.lock:
            bucket = self.buckets.get(key)
            if bucket is None:
                bucket = self.buckets[key] = TokenBucket(
                    self.per_minute, self.per_minute / 60.0, self.clock)
            return bucket.allow()
