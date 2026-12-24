import random
import threading
from fractions import Fraction

import pytest

from ch19_rate_limiter import (SECOND, FixedWindow, Limit, RateLimiter,
                               SlidingLog, TokenBucket)
from test_ch19_lru import FakeClock


def test_fixed_window_and_its_weak_point():
    # [region test1]
    clock = FakeClock()
    limiter = FixedWindow(limit=5, window_s=10, clock=clock)
    clock.now = 9 * SECOND
    assert [limiter.allow("lena") for _ in range(6)] == [True] * 5 + [False]
    assert limiter.allow("omar")               # each user has a counter
    clock.now = 10 * SECOND                    # one second later
    assert [limiter.allow("lena") for _ in range(6)] == [True] * 5 + [False]
    # So 10 requests passed in one second, although the limit is 5.
    # [end test1]


def test_sliding_log():
    # [region test2]
    clock = FakeClock()
    limiter = SlidingLog(limit=5, window_s=10, clock=clock)
    clock.now = 9 * SECOND
    assert [limiter.allow("lena") for _ in range(6)] == [True] * 5 + [False]
    clock.now = 10 * SECOND
    assert not limiter.allow("lena")
    clock.now = 19 * SECOND - 1                # one nanosecond too early
    assert not limiter.allow("lena")
    clock.now = 19 * SECOND
    assert limiter.allow("lena")
    # [end test2]


def test_sliding_log_random():
    for seed in range(200):
        rng, clock = random.Random(seed), FakeClock()
        limit, window = rng.randint(1, 5), rng.randint(1, 6)
        limiter = SlidingLog(limit, window, clock)
        passed = []
        for _ in range(150):
            clock.now += rng.choice([0, 1, SECOND // 3, SECOND])
            start = clock.now - window * SECOND
            want = sum(start < t <= clock.now for t in passed) < limit
            assert limiter.allow("u") == want
            if want:
                passed.append(clock.now)


def test_fixed_window_random():
    for seed in range(200):
        rng, clock = random.Random(seed), FakeClock()
        limit, window = rng.randint(1, 5), rng.randint(1, 6)
        limiter = FixedWindow(limit, window, clock)
        passed = []
        for _ in range(150):
            clock.now += rng.choice([0, 1, SECOND // 3, SECOND])
            number = clock.now // (window * SECOND)
            same = [t for t in passed if t // (window * SECOND) == number]
            assert limiter.allow("u") == (len(same) < limit)
            if len(same) < limit:
                passed.append(clock.now)


class SlowBucket:
    """The same rule with exact fractions of a token."""

    def __init__(self, limit, now):
        self.limit, self.last = limit, now
        self.tokens = Fraction(limit.capacity)

    def refill(self, now):
        rate = Fraction(self.limit.refill, self.limit.period_s * SECOND)
        self.tokens = min(Fraction(self.limit.capacity),
                          self.tokens + (now - self.last) * rate)
        self.last = now


def random_limit(rng):
    return Limit(rng.randint(3, 8), rng.randint(1, 5), rng.randint(1, 7))


def test_bucket_random():
    for seed in range(300):
        rng = random.Random(seed)
        limit, now = random_limit(rng), rng.randint(0, 10**18)
        fast, slow = TokenBucket(limit, now), SlowBucket(limit, now)
        for _ in range(100):
            now += rng.choice([0, 1, 7, SECOND // 3, SECOND, 5 * SECOND])
            cost = rng.randint(1, 3)
            slow.refill(now)
            wait = fast.wait_ns(cost, now)
            assert (wait == 0) == (slow.tokens >= cost)
            if wait == 0:
                fast.take(cost)
                slow.tokens -= cost
            else:                               # retry time is exact
                rate = Fraction(limit.refill, limit.period_s * SECOND)
                assert slow.tokens + wait * rate >= cost
                assert slow.tokens + (wait - 1) * rate < cost


def test_bucket_clock_step_back():
    bucket = TokenBucket(Limit(1, 1), now=100 * SECOND)
    bucket.take(1)
    assert bucket.wait_ns(1, 50 * SECOND) == SECOND
    assert bucket.wait_ns(1, 101 * SECOND) == 0     # not 51 tokens


def test_both_limits():
    # [region test4]
    clock = FakeClock()
    limiter = RateLimiter(per_user=Limit(capacity=3, refill=1),
                          overall=Limit(capacity=4, refill=2),
                          clock=clock)
    assert all(limiter.allow("lena").allowed for _ in range(3))
    assert limiter.allow("lena").blocked_by == "user"
    assert limiter.allow("omar").allowed           # global is now empty
    refused = limiter.allow("omar")
    assert refused.blocked_by == "global"
    assert refused.retry_after_ns == SECOND // 2
    clock.now += SECOND // 2                       # 1 global token back
    assert limiter.allow("omar").allowed
    # [end test4]


def test_refused_request_costs_nothing():
    clock = FakeClock()
    limiter = RateLimiter(Limit(2, 1, 1000), Limit(1, 1, 1), clock)
    assert limiter.allow("a").allowed
    for _ in range(50):
        assert limiter.allow("b").blocked_by == "global"
    clock.now = SECOND
    assert limiter.allow("b").allowed
    clock.now = 2 * SECOND
    assert limiter.allow("b").allowed      # b still had both tokens


def test_zero_and_negative_limits_are_refused():
    for bad in ((0, 1), (1, 0), (-1, 1), (1, -1)):
        for make in (Limit, FixedWindow, SlidingLog):
            with pytest.raises(ValueError):
                make(*bad)
    with pytest.raises(ValueError):
        Limit(1, 1, 0)


def test_impossible_cost():
    limiter = RateLimiter(Limit(3, 1), Limit(10, 1), FakeClock())
    for bad in (0, -1, 4):
        with pytest.raises(ValueError):
            limiter.allow("a", bad)


def test_both_random():
    for seed in range(300):
        rng, clock = random.Random(seed), FakeClock()
        per_user, overall = random_limit(rng), random_limit(rng)
        fast = RateLimiter(per_user, overall, clock)
        slow_all, slow = SlowBucket(overall, 0), {}
        for _ in range(150):
            clock.now += rng.choice([0, 1, 7, SECOND // 3, SECOND])
            user, cost = rng.choice("abc"), rng.randint(1, 3)
            mine = slow.setdefault(user, SlowBucket(per_user, clock.now))
            mine.refill(clock.now)
            slow_all.refill(clock.now)
            want = mine.tokens >= cost and slow_all.tokens >= cost
            assert fast.allow(user, cost).allowed == want
            if want:
                mine.tokens -= cost
                slow_all.tokens -= cost
            if rng.random() < 0.1:
                fast.forget_idle_users()        # must change nothing


def test_forget_idle_users():
    clock = FakeClock()
    limiter = RateLimiter(Limit(2, 1), Limit(100, 100), clock)
    limiter.allow("a")
    assert limiter.forget_idle_users() == 0
    clock.now = SECOND
    limiter.allow("b")
    assert limiter.forget_idle_users() == 1     # only "a" is full again


def test_threads_never_pass_the_limit():
    # [region threads]
    limiter = RateLimiter(per_user=Limit(50, 1), overall=Limit(120, 1),
                          clock=FakeClock())        # time stands still
    passed: list[str] = []

    def work(user: str) -> None:
        for _ in range(500):
            if limiter.allow(user).allowed:
                passed.append(user)

    threads = [threading.Thread(target=work, args=(user,))
               for user in "aabbcc"]                # 2 threads per user
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len(passed) == 120
    assert all(passed.count(user) <= 50 for user in "abc")
    # [end threads]
