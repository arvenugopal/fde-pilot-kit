"""Retry with full jitter and one deadline for all attempts."""
import random
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import TypeVar

T = TypeVar("T")


# [region errors]
class RetryableError(Exception):
    """A timeout, a 429 or a 5xx: the same call may work later."""

    def __init__(self, text: str, retry_after_s: float = 0) -> None:
        super().__init__(text)
        self.retry_after_s = max(0.0, retry_after_s)


class DeadlineExceeded(Exception):
    """No time left for another attempt."""


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 4
    base_s: float = 0.5
    cap_s: float = 8.0
    attempt_timeout_s: float = 10.0
    deadline_s: float = 25.0  # for all attempts together
# [end errors]


# [region header]
def parse_retry_after(value: str | None, now: datetime) -> float:
    """Seconds to wait. The header holds seconds or an HTTP date."""
    if not value:
        return 0.0
    try:
        seconds = float(value)
    except ValueError:
        try:
            when = parsedate_to_datetime(value)
        except (TypeError, ValueError):
            return 0.0
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        seconds = (when - now).total_seconds()
    return seconds if 0 <= seconds < float("inf") else 0.0
# [end header]


# [region retry]
def call_with_retry(
    call: Callable[[float], T],  # gets its own timeout in seconds
    policy: RetryPolicy = RetryPolicy(),
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    rng: Callable[[], float] = random.random,
) -> T:
    if policy.max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")
    end = clock() + policy.deadline_s
    for attempt in range(policy.max_attempts):
        left = end - clock()
        if left <= 0:
            raise DeadlineExceeded("no time for another attempt")
        try:
            return call(min(policy.attempt_timeout_s, left))
        except RetryableError as error:
            if attempt == policy.max_attempts - 1:
                raise
            highest = min(policy.cap_s, policy.base_s * 2 ** min(attempt, 30))
            wait = error.retry_after_s + rng() * highest
            if clock() + wait >= end:
                raise DeadlineExceeded("next wait is too long") from error
            sleep(wait)
    raise AssertionError("not reachable")
# [end retry]
