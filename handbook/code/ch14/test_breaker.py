import threading

import pytest

from breaker import CircuitBreaker, CircuitOpen
from retry import RetryableError


class Clock:
    now = 0.0

    def __call__(self):
        return self.now


def fail():
    raise RetryableError("503")


def make(max_failures=3, open_s=30):
    clock = Clock()
    return CircuitBreaker(max_failures, open_s, clock), clock


def break_it(breaker, times=3):
    for _ in range(times):
        with pytest.raises(RetryableError):
            breaker.call(fail)


def test_opens_after_failures_in_a_row():
    breaker, _ = make()
    break_it(breaker)
    calls = []
    with pytest.raises(CircuitOpen):
        breaker.call(lambda: calls.append(1))
    assert calls == []


def test_success_resets_the_count():
    breaker, _ = make()
    break_it(breaker, 2)
    assert breaker.call(lambda: "ok") == "ok"
    break_it(breaker, 2)
    assert breaker.call(lambda: "ok") == "ok"


def test_trial_closes_or_opens_again():
    breaker, clock = make()
    break_it(breaker)
    clock.now = 30
    break_it(breaker, 1)  # the trial fails
    clock.now = 59
    with pytest.raises(CircuitOpen):
        breaker.call(lambda: "ok")
    clock.now = 60
    assert breaker.call(lambda: "ok") == "ok"
    break_it(breaker, 2)  # closed again: two failures are allowed
    assert breaker.call(lambda: "ok") == "ok"


def test_bad_request_does_not_open():
    breaker, _ = make(max_failures=1)

    def bad():
        raise ValueError("400")
    for _ in range(5):
        with pytest.raises(ValueError):
            breaker.call(bad)
    assert breaker.call(lambda: "ok") == "ok"


def test_trial_with_unknown_result_frees_the_place():
    breaker, clock = make()
    break_it(breaker)
    clock.now = 31

    def cancelled():
        raise KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt):
        breaker.call(cancelled)
    assert breaker.call(lambda: "ok") == "ok"


def test_only_one_trial_at_the_same_time():
    breaker, clock = make()
    break_it(breaker)
    clock.now = 31
    started, go_on, refused = threading.Event(), threading.Event(), []

    def slow():
        started.set()
        go_on.wait(5)
        return "ok"
    worker = threading.Thread(target=lambda: breaker.call(slow))
    worker.start()
    started.wait(5)
    for _ in range(10):
        try:
            breaker.call(lambda: "ok")
        except CircuitOpen:
            refused.append(1)
    go_on.set()
    worker.join()
    assert len(refused) == 10
    assert breaker.call(lambda: "ok") == "ok"


def test_late_success_of_an_old_call_does_not_close():
    breaker, _ = make()

    def slow_success():
        break_it(breaker)  # the circuit opens while we are waiting
        return "ok"
    assert breaker.call(slow_success) == "ok"
    with pytest.raises(CircuitOpen):
        breaker.call(lambda: "ok")


def test_limit_a_partial_failure_never_opens_it():
    """Four of five calls fail, but never five in a row."""
    breaker, _ = make(max_failures=5)
    for _ in range(200):
        break_it(breaker, 4)
        assert breaker.call(lambda: "ok") == "ok"
