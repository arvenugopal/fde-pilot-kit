from datetime import datetime, timezone

import pytest

from retry import (DeadlineExceeded, RetryableError, RetryPolicy,
                   call_with_retry, parse_retry_after)


class FakeTime:
    def __init__(self):
        self.now, self.sleeps = 100.0, []

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


def run(results, policy=RetryPolicy(), rng=lambda: 1.0, cost_s=0.0):
    """Each result is a value or an exception. Each call costs time."""
    fake, timeouts, queue = FakeTime(), [], list(results)

    def call(timeout_s):
        timeouts.append(timeout_s)
        fake.now += min(cost_s, timeout_s)
        item = queue.pop(0)
        if isinstance(item, Exception):
            raise item
        return item
    try:
        value = call_with_retry(call, policy, fake.clock, fake.sleep, rng)
    except Exception as error:
        value = error
    return value, fake, timeouts


BUSY = RetryableError("busy")


def test_first_try_works():
    value, fake, _ = run(["ok"])
    assert value == "ok" and fake.sleeps == []


def test_waits_grow_and_stop_at_the_cap():
    policy = RetryPolicy(max_attempts=7, deadline_s=1000)
    value, fake, _ = run([BUSY] * 6 + ["ok"], policy)
    assert value == "ok"
    assert fake.sleeps == [0.5, 1.0, 2.0, 4.0, 8.0, 8.0]


def test_full_jitter_uses_the_whole_range():
    _, fake, _ = run([BUSY, "ok"], rng=lambda: 0.0)
    assert fake.sleeps == [0.0]


def test_gives_up_after_max_attempts():
    value, fake, timeouts = run([BUSY] * 4)
    assert value is BUSY and len(timeouts) == 4 and len(fake.sleeps) == 3


def test_other_errors_are_not_retried():
    value, _, timeouts = run([ValueError("bad request"), "ok"])
    assert isinstance(value, ValueError) and len(timeouts) == 1


def test_deadline_covers_all_attempts():
    value, fake, timeouts = run([BUSY] * 4, cost_s=10)
    assert isinstance(value, DeadlineExceeded)
    assert timeouts == [10, 10, pytest.approx(3.5)]
    assert fake.now - 100 <= 25


def test_retry_after_is_respected():
    value, fake, _ = run([RetryableError("429", retry_after_s=3), "ok"])
    assert value == "ok" and fake.sleeps == [3.5]
    value, fake, _ = run([RetryableError("429", retry_after_s=60), "ok"])
    assert isinstance(value, DeadlineExceeded) and fake.sleeps == []


def test_policy_without_attempts():
    value, _, _ = run([], RetryPolicy(max_attempts=0))
    assert isinstance(value, ValueError)


def test_many_clients_spread_out():
    import random
    waits = []
    for seed in range(1000):
        _, fake, _ = run([BUSY, BUSY, BUSY, "ok"],
                         rng=random.Random(seed).random)
        waits.append(fake.sleeps[2])
    assert min(waits) < 0.1 and max(waits) > 1.9
    assert 0.9 < sum(waits) / 1000 < 1.1


NOW = datetime(2026, 12, 23, 12, 0, 0, tzinfo=timezone.utc)


@pytest.mark.parametrize("value, seconds", [
    ("3", 3), ("0", 0), ("1.5", 1.5), (None, 0), ("", 0), ("soon", 0),
    ("-5", 0), ("nan", 0), ("inf", 0),
    ("Wed, 23 Dec 2026 12:00:30 GMT", 30),
    ("Wed, 23 Dec 2026 11:00:00 GMT", 0),  # a date in the past
])
def test_retry_after_header(value, seconds):
    assert parse_retry_after(value, NOW) == seconds


def test_negative_wait_does_not_crash():
    value, fake, _ = run([RetryableError("429", retry_after_s=-60), "ok"])
    assert value == "ok" and fake.sleeps == [0.5]


def test_very_many_attempts_do_not_overflow():
    policy = RetryPolicy(max_attempts=1100, deadline_s=1e9)
    value, _, _ = run([BUSY] * 1099 + ["ok"], policy)
    assert value == "ok"
