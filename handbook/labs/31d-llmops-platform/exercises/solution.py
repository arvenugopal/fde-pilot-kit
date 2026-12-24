"""Track 4 exercises, worked answers. Compare with starter.py.

    LAB=solution python3 -m pytest \
        handbook/labs/31d-llmops-platform/exercises
"""

from __future__ import annotations

import hashlib
import json
import math


# Lab 2 ------------------------------------------------------------------
def bucket_take(tokens: float, last: float, now: float, rate: float,
                burst: int, cost: float = 1.0):
    """Refill, then try to take `cost`. Returns (ok, tokens, wait_s)."""
    tokens = min(burst, tokens + (now - last) * rate)
    if tokens >= cost:
        return True, tokens - cost, 0.0
    return False, tokens, (cost - tokens) / rate


def luhn_ok(digits: str) -> bool:
    """True if the card number's check digit is right."""
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 1:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
    return total % 10 == 0


# Lab 3 ------------------------------------------------------------------
def next_breaker_state(state: str, event: str, errors: int,
                       limit: int) -> tuple[str, int]:
    """States closed/open/half_open. Events success/failure/timer.

    Returns (new state, errors in a row).
    """
    if event == "success":
        return "closed", 0
    if event == "timer":
        return ("half_open" if state == "open" else state), errors
    errors += 1
    if state == "half_open" or errors >= limit:
        return "open", errors
    return state, errors


def cache_key(team: str, model: str, messages: list[dict],
              temperature: float | None, max_tokens: int) -> str:
    """sha256 of a canonical JSON of all five inputs."""
    blob = json.dumps({"t": team, "m": model, "msgs": messages,
                       "temp": temperature, "max": max_tokens},
                      sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()


# Lab 4 ------------------------------------------------------------------
def percentile(values: list[float], p: float) -> float:
    """Nearest rank. Empty list gives 0.0."""
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[max(1, math.ceil(p / 100 * len(ordered))) - 1]


# Lab 5 ------------------------------------------------------------------
def should_rollback(ok: int, errors: int, prod_ok: int, prod_errors: int,
                    min_requests: int = 20, max_error_rate: float = 0.05,
                    max_extra: float = 0.03) -> bool:
    """Roll back if the canary breaks a limit, after min_requests."""
    n = ok + errors
    if n < min_requests:
        return False
    rate = errors / n
    if rate > max_error_rate:
        return True
    pn = prod_ok + prod_errors
    return pn >= min_requests and rate > prod_errors / pn + max_extra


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
