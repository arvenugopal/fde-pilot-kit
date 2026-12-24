"""Time, in one place, so the tests can control it.

RealClock really waits. FakeClock moves forward at once when asked to
sleep. Rate limits, breakers, cache expiry and latency all read the
clock, so the tests and the demo give the same numbers every time.
"""

from __future__ import annotations

import threading
import time


class RealClock:
    def now(self) -> float:
        return time.monotonic()

    def sleep(self, seconds: float) -> None:
        if seconds > 0:
            time.sleep(seconds)

    def day(self) -> str:
        return time.strftime("%Y-%m-%d", time.gmtime())


class FakeClock:
    def __init__(self, start: float = 1_000.0):
        self._t = start
        self._lock = threading.Lock()

    def now(self) -> float:
        with self._lock:
            return self._t

    def sleep(self, seconds: float) -> None:
        with self._lock:
            self._t += max(0.0, seconds)

    def advance(self, seconds: float) -> None:
        self.sleep(seconds)

    def day(self) -> str:
        return f"day-{int(self.now() // 86_400)}"
