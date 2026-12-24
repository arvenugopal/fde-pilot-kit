"""Lab 4: timeouts, retries with backoff and jitter, circuit breaker."""

from __future__ import annotations

import random
import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout

from .tools import TransientError


class ToolTimeout(Exception):
    pass


class CircuitOpen(Exception):
    pass


# [region backoff]
def backoff_delays(retries: int, base_s: float, cap_s: float,
                   rng: random.Random) -> list[float]:
    """Full jitter: a random wait between 0 and min(cap, base * 2^n)."""
    return [rng.uniform(0, min(cap_s, base_s * 2 ** n))
            for n in range(retries)]
# [end backoff]


# [region breaker]
class CircuitBreaker:
    """closed -> open after `threshold` failures in a row.
    open -> half_open after `reset_s`. One trial call decides."""

    def __init__(self, threshold: int, reset_s: float,
                 clock=time.monotonic) -> None:
        self.threshold, self.reset_s, self.clock = threshold, reset_s, clock
        self.failures, self.state, self.opened = 0, "closed", 0.0

    def allow(self) -> bool:
        if self.state == "open" and self.clock() - self.opened >= \
                self.reset_s:
            self.state = "half_open"
        return self.state != "open"

    def success(self) -> None:
        self.failures, self.state = 0, "closed"

    def failure(self) -> None:
        self.failures += 1
        if self.state == "half_open" or self.failures >= self.threshold:
            self.state, self.opened = "open", self.clock()
# [end breaker]


_POOL = ThreadPoolExecutor(max_workers=8, thread_name_prefix="tool")


# [region call]
def call_with_policy(fn, timeout_s: float, retries: int,
                     breaker: CircuitBreaker, idempotent: bool,
                     rng: random.Random, sleep=time.sleep,
                     base_s: float = 0.05, cap_s: float = 1.0):
    """Run fn() with a timeout. Retry transient errors and timeouts, but
    only for idempotent tools. Returns (result, attempts)."""
    delays = backoff_delays(retries if idempotent else 0, base_s, cap_s,
                            rng)
    for attempt in range(len(delays) + 1):
        if not breaker.allow():
            raise CircuitOpen("tool is paused after repeated failures")
        future = _POOL.submit(fn)
        try:
            result = future.result(timeout=timeout_s)
        except FutureTimeout:
            # The thread may still run. A write may still happen.
            breaker.failure()
            error: Exception = ToolTimeout(f"no answer in {timeout_s}s")
        except TransientError as err:
            breaker.failure()
            error = err
        else:
            breaker.success()
            return result, attempt + 1
        if attempt < len(delays):
            sleep(delays[attempt])
    raise error
# [end call]
