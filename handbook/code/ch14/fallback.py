"""Put the parts together: retry, breaker, second model, honest answer."""
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace

from breaker import CircuitBreaker, CircuitOpen
from retry import (DeadlineExceeded, RetryableError, RetryPolicy,
                   call_with_retry)


# [region fallback]
@dataclass(frozen=True)
class Route:
    name: str
    call_model: Callable[[str, float], str]  # (question, timeout) -> text
    breaker: CircuitBreaker
    policy: RetryPolicy


SORRY = "I cannot answer now. Please try again in a few minutes."


def answer(question: str, routes: Sequence[Route], deadline_s: float = 25,
           clock: Callable[[], float] = time.monotonic,
           sleep: Callable[[float], None] = time.sleep) -> tuple[str, str]:
    """Return (route name, text). Log the route name for each request."""
    end = clock() + deadline_s  # one deadline for all routes together
    for route in routes:
        left = end - clock()
        if left <= 0:
            break
        policy = replace(route.policy,
                         deadline_s=min(route.policy.deadline_s, left))

        def one_attempt(timeout_s: float, route: Route = route) -> str:
            return route.breaker.call(
                lambda: route.call_model(question, timeout_s))
        try:
            return route.name, call_with_retry(one_attempt, policy,
                                               clock, sleep)
        except (RetryableError, DeadlineExceeded, CircuitOpen):
            continue  # log it, then try the next route
    return "none", SORRY
# [end fallback]
