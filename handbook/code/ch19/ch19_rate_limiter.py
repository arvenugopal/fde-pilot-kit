"""Rate limiters. All times are whole nanoseconds (no float errors)."""
# [region head]
import threading
import time
from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass

SECOND = 1_000_000_000                     # in nanoseconds
Clock = Callable[[], int]
# [end head]


# [region fixed]
class FixedWindow:
    """At most `limit` requests per user in each clock window."""

    def __init__(self, limit: int, window_s: int,
                 clock: Clock = time.monotonic_ns) -> None:
        if limit < 1 or window_s < 1:
            raise ValueError("limit and window_s must be at least 1")
        self._limit = limit
        self._window = window_s * SECOND
        self._clock = clock
        self._seen: dict[str, tuple[int, int]] = {}  # window, count

    def allow(self, user: str) -> bool:
        window = self._clock() // self._window
        old_window, count = self._seen.get(user, (window, 0))
        if old_window != window:
            count = 0                      # a new window has started
        if count >= self._limit:
            return False
        self._seen[user] = (window, count + 1)
        return True
# [end fixed]


# [region sliding]
class SlidingLog:
    """At most `limit` requests per user in any `window_s` seconds."""

    def __init__(self, limit: int, window_s: int,
                 clock: Clock = time.monotonic_ns) -> None:
        if limit < 1 or window_s < 1:
            raise ValueError("limit and window_s must be at least 1")
        self._limit = limit
        self._window = window_s * SECOND
        self._clock = clock
        self._times: defaultdict[str, deque[int]] = defaultdict(deque)

    def allow(self, user: str) -> bool:
        now = self._clock()
        times = self._times[user]
        while times and times[0] <= now - self._window:
            times.popleft()                # too old, does not count
        if len(times) >= self._limit:
            return False
        times.append(now)
        return True
# [end sliding]


# [region bucket]
@dataclass(frozen=True)
class Limit:
    capacity: int            # the largest burst, in tokens
    refill: int              # so many new tokens ...
    period_s: int = 1        # ... in so many seconds

    def __post_init__(self) -> None:
        if min(self.capacity, self.refill, self.period_s) < 1:
            raise ValueError("all three numbers must be at least 1")


class TokenBucket:
    """Not thread-safe alone. The caller must hold a lock."""

    def __init__(self, limit: Limit, now: int) -> None:
        self._limit = limit
        # One token is cut into many small units, so that each
        # nanosecond brings exactly `refill` units. No rounding.
        self._token = limit.period_s * SECOND
        self._full = limit.capacity * self._token
        self._units = self._full           # a new bucket is full
        self._last = now

    def wait_ns(self, cost: int, now: int) -> int:
        """Refill, then: 0 if `cost` tokens are there, else the wait."""
        if now > self._last:               # ignore a clock step back
            new = (now - self._last) * self._limit.refill
            self._units = min(self._full, self._units + new)
            self._last = now
        missing = cost * self._token - self._units
        if missing <= 0:
            return 0
        return -(-missing // self._limit.refill)       # round up

    def take(self, cost: int) -> None:
        self._units -= cost * self._token

    def is_full(self) -> bool:
        return self._units == self._full
# [end bucket]


# [region both]
@dataclass(frozen=True)
class Decision:
    allowed: bool
    blocked_by: str = ""         # "user" or "global"
    retry_after_ns: int = 0


class RateLimiter:
    """A limit per user and one global limit, checked together."""

    def __init__(self, per_user: Limit, overall: Limit,
                 clock: Clock = time.monotonic_ns) -> None:
        self._per_user = per_user
        self._clock = clock
        self._lock = threading.Lock()
        self._global = TokenBucket(overall, clock())
        self._users: dict[str, TokenBucket] = {}
        self._max_cost = min(per_user.capacity, overall.capacity)

    def allow(self, user: str, cost: int = 1) -> Decision:
        if not 1 <= cost <= self._max_cost:
            raise ValueError("this cost can never be allowed")
        with self._lock:
            now = self._clock()            # read it inside the lock
            bucket = self._users.get(user)
            if bucket is None:
                bucket = TokenBucket(self._per_user, now)
                self._users[user] = bucket
            # Step 1: ask both buckets. Nothing is taken yet.
            user_wait = bucket.wait_ns(cost, now)
            global_wait = self._global.wait_ns(cost, now)
            wait = max(user_wait, global_wait)
            if wait > 0:
                who = "user" if user_wait >= global_wait else "global"
                return Decision(False, who, wait)
            # Step 2: both said yes, so take from both.
            bucket.take(cost)
            self._global.take(cost)
            return Decision(True)
# [end both]

    # [region forget]
    def forget_idle_users(self) -> int:
        """A full bucket is the same as a new one, so drop it."""
        with self._lock:
            now = self._clock()
            for bucket in self._users.values():
                bucket.wait_ns(1, now)                   # refill it
            idle = [user for user, bucket in self._users.items()
                    if bucket.is_full()]
            for user in idle:
                del self._users[user]
            return len(idle)
    # [end forget]
