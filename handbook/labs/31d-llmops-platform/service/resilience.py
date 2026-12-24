"""Lab 3: retries, timeouts, circuit breakers and the fallback chain."""

from __future__ import annotations

import hashlib
import threading

from .providers import ProviderError


# [region breaker]
class CircuitBreaker:
    """closed: calls go through. open: calls are skipped at once.

    After `failures` errors in a row the breaker opens for `open_s`
    seconds. Then one trial call may pass (half-open). Success closes
    it again; failure opens it for another `open_s`.
    """

    def __init__(self, failures: int, open_s: float, clock):
        self.limit, self.open_s, self.clock = failures, open_s, clock
        self.errors, self.opened_at, self.trial = 0, None, False
        self.lock = threading.Lock()

    @property
    def state(self) -> str:
        if self.opened_at is None:
            return "closed"
        if self.clock.now() - self.opened_at >= self.open_s:
            return "half_open"
        return "open"

    def allow(self) -> bool:
        with self.lock:
            state = self.state
            if state == "closed":
                return True
            if state == "half_open" and not self.trial:
                self.trial = True          # exactly one trial call
                return True
            return False

    def success(self) -> None:
        with self.lock:
            self.errors, self.opened_at, self.trial = 0, None, False

    def failure(self) -> None:
        with self.lock:
            self.errors += 1
            if self.trial or self.errors >= self.limit:
                self.opened_at, self.trial = self.clock.now(), False
# [end breaker]


def backoff_s(attempt: int, base_ms: int, max_ms: int, key: str) -> float:
    """Exponential backoff with full jitter, from a hash (repeatable)."""
    cap = min(max_ms, base_ms * 2 ** attempt)
    h = hashlib.sha256(f"{key}:{attempt}".encode()).hexdigest()
    return cap * (int(h[:8], 16) / 16 ** 8) / 1000


class AllFailed(Exception):
    def __init__(self, attempts: list[dict]):
        super().__init__("all providers failed")
        self.attempts = attempts

    @property
    def all_timeouts(self) -> bool:
        tried = [a for a in self.attempts if a["outcome"] not in
                 {"breaker_open", "disabled", "no_time_left"}]
        return bool(tried) and all(a["outcome"] == "timeout"
                                   for a in tried)


# [region router]
class Router:
    """Try each provider of the route in order, with retries.

    The whole request has a deadline of twice the route timeout, so a
    long chain cannot keep a caller waiting for ever.
    """

    def __init__(self, settings, providers: dict, clock, tracer=None):
        self.s, self.providers, self.clock = settings, providers, clock
        self.tracer = tracer
        self.breakers = {name: CircuitBreaker(
            settings.breaker_failures, settings.breaker_open_s, clock)
            for name in providers}

    def call(self, route, messages, max_tokens, request_id, span=None):
        attempts: list[dict] = []
        deadline = self.clock.now() + 2 * route.timeout_ms / 1000
        for name in route.chain:
            provider, breaker = self.providers[name], self.breakers[name]
            if not provider.enabled:
                attempts.append({"provider": name, "outcome": "disabled"})
                continue
            for attempt in range(route.retries + 1):
                if not breaker.allow():
                    attempts.append({"provider": name,
                                     "outcome": "breaker_open"})
                    break
                if attempt:
                    self.clock.sleep(backoff_s(
                        attempt, self.s.retry_base_ms,
                        self.s.retry_max_ms, request_id))
                left = deadline - self.clock.now()
                if left <= 0:
                    attempts.append({"provider": name,
                                     "outcome": "no_time_left"})
                    raise AllFailed(attempts)
                timeout = min(route.timeout_ms / 1000, left)
                with self._span(span, name, attempt) as child:
                    try:
                        done = provider.complete(
                            messages, max_tokens, timeout, request_id,
                            f"{name}:{attempt}")
                    except ProviderError as exc:
                        breaker.failure()
                        attempts.append({"provider": name,
                                         "outcome": exc.kind})
                        child.attrs["outcome"] = exc.kind
                        continue
                breaker.success()
                child.attrs["outcome"] = "ok"
                attempts.append({"provider": name, "outcome": "ok"})
                return done, attempts
        raise AllFailed(attempts)
# [end router]

    def _span(self, parent, provider, attempt):
        if self.tracer is None or parent is None:
            from .observability import NullSpan
            return NullSpan()
        return self.tracer.span("provider.call", parent, {
            "provider": provider, "attempt": attempt})
