"""Track 4 exercises. Fill in each TODO, then run the tests.

    python3 -m pytest handbook/labs/31d-llmops-platform/exercises
"""

from __future__ import annotations

import hashlib  # noqa: F401  (your answer needs it)
import json  # noqa: F401  (your answer needs it)
import math  # noqa: F401  (your answer needs it)


# Lab 2 ------------------------------------------------------------------
def bucket_take(tokens: float, last: float, now: float, rate: float,
                burst: int, cost: float = 1.0):
    """Refill, then try to take `cost`. Returns (ok, tokens, wait_s)."""
    # TODO: refill by (now - last) * rate, cap at burst
    raise NotImplementedError(
        "bucket_take: refill by (now - last) * rate, cap at burst")


def luhn_ok(digits: str) -> bool:
    """True if the card number's check digit is right."""
    # TODO: from the right, double every second digit
    raise NotImplementedError(
        "luhn_ok: from the right, double every second digit")


# Lab 3 ------------------------------------------------------------------
def next_breaker_state(state: str, event: str, errors: int,
                       limit: int) -> tuple[str, int]:
    """States closed/open/half_open. Events success/failure/timer.

    Returns (new state, errors in a row).
    """
    # TODO: success closes; timer opens to half_open
    raise NotImplementedError(
        "next_breaker_state: success closes; timer opens to half_open")


def cache_key(team: str, model: str, messages: list[dict],
              temperature: float | None, max_tokens: int) -> str:
    """sha256 of a canonical JSON of all five inputs."""
    # TODO: json.dumps(..., sort_keys=True), then sha256
    raise NotImplementedError(
        "cache_key: json.dumps(..., sort_keys=True), then sha256")


# Lab 4 ------------------------------------------------------------------
def percentile(values: list[float], p: float) -> float:
    """Nearest rank. Empty list gives 0.0."""
    # TODO: sort, rank = ceil(p / 100 * n), index rank - 1
    raise NotImplementedError(
        "percentile: sort, rank = ceil(p / 100 * n), index rank - 1")


# Lab 5 ------------------------------------------------------------------
def should_rollback(ok: int, errors: int, prod_ok: int, prod_errors: int,
                    min_requests: int = 20, max_error_rate: float = 0.05,
                    max_extra: float = 0.03) -> bool:
    """Roll back if the canary breaks a limit, after min_requests."""
    # TODO: too few requests: False; then two limits
    raise NotImplementedError(
        "should_rollback: too few requests: False; then two limits")


def _demo() -> None:
    print(bucket_take(0.5, 0.0, 1.0, 1.0, 3))
    print(luhn_ok("4111111111111111"), percentile([5, 1, 9, 3], 50))
    print(next_breaker_state("closed", "failure", 4, 5))
    print(cache_key("a", "m", [], 0, 1)[:12], should_rollback(15, 5, 0, 0))


if __name__ == "__main__":
    try:
        _demo()
    except NotImplementedError as todo:
        print("TODO left:", todo)
