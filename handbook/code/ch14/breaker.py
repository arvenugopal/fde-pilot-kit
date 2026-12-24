"""Circuit breaker: stop calling a dependency that is down."""
import threading
import time
from collections.abc import Callable
from typing import TypeVar

from retry import RetryableError

T = TypeVar("T")


# [region breaker]
class CircuitOpen(Exception):
    """We did not call. Use the fallback now."""


class CircuitBreaker:
    def __init__(self, max_failures: int = 5, open_s: float = 30,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self._max_failures = max_failures
        self._open_s = open_s
        self._clock = clock
        self._lock = threading.Lock()
        self._failures = 0  # failures in a row
        self._opened_at: float | None = None
        self._trial_running = False

    def call(self, action: Callable[[], T]) -> T:
        trial = self._enter()
        try:
            result = action()
        except RetryableError:
            self._leave(trial, "failed")
            raise
        except BaseException:  # our own bug, a 400, or a cancelled call
            self._leave(trial, "unknown")
            raise
        self._leave(trial, "worked")
        return result
# [end breaker]

# [region states]
    def _enter(self) -> bool:
        with self._lock:
            if self._opened_at is None:
                return False  # closed: normal work
            waited = self._clock() - self._opened_at
            if waited < self._open_s or self._trial_running:
                raise CircuitOpen
            self._trial_running = True
            return True  # half open: exactly one trial call

    def _leave(self, trial: bool, outcome: str) -> None:
        with self._lock:
            if trial:
                self._trial_running = False
            elif self._opened_at is not None:
                return  # an old call ends late: it changes nothing
            if outcome == "worked":
                self._failures, self._opened_at = 0, None
            elif outcome == "failed":
                self._failures += 1
                if trial or self._failures >= self._max_failures:
                    self._opened_at = self._clock()
# [end states]
