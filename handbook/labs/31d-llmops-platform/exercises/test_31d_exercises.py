"""Tests for exercises/starter.py (or solution.py with LAB=solution)."""

import pytest


def test_bucket_take(lab):
    ok, tokens, wait = lab.bucket_take(3, 0.0, 0.0, 1.0, 3)
    assert ok and tokens == 2 and wait == 0
    ok, tokens, wait = lab.bucket_take(0.25, 0.0, 0.25, 1.0, 3)
    assert not ok and tokens == 0.5 and wait == pytest.approx(0.5)
    ok, tokens, _ = lab.bucket_take(0, 0.0, 100.0, 1.0, 3)
    assert ok and tokens == 2                 # capped at burst


def test_luhn_ok(lab):
    assert lab.luhn_ok("4111111111111111")
    assert lab.luhn_ok("5500005555555559")
    assert not lab.luhn_ok("4111111111111112")


def test_next_breaker_state(lab):
    s, e = "closed", 0
    for _ in range(3):
        s, e = lab.next_breaker_state(s, "failure", e, 3)
    assert s == "open"
    s, e = lab.next_breaker_state(s, "timer", e, 3)
    assert s == "half_open"
    assert lab.next_breaker_state(s, "failure", e, 3)[0] == "open"
    assert lab.next_breaker_state("half_open", "success", 5, 3) == \
        ("closed", 0)
    assert lab.next_breaker_state("closed", "failure", 0, 3) == \
        ("closed", 1)


def test_cache_key(lab):
    m1 = [{"role": "user", "content": "hi"}]
    m2 = [{"content": "hi", "role": "user"}]       # same, other order
    k = lab.cache_key("a", "chat", m1, 0, 10)
    assert k == lab.cache_key("a", "chat", m2, 0, 10)
    assert k != lab.cache_key("b", "chat", m1, 0, 10)
    assert k != lab.cache_key("a", "chat", m1, 0, 11)
    assert len(k) == 64


def test_percentile(lab):
    assert lab.percentile(list(range(1, 101)), 95) == 95
    assert lab.percentile([3, 1, 2], 50) == 2
    assert lab.percentile([], 99) == 0.0


def test_should_rollback(lab):
    assert not lab.should_rollback(5, 5, 0, 0)          # too early
    assert lab.should_rollback(15, 5, 0, 0)             # 25% errors
    assert not lab.should_rollback(99, 1, 100, 0)       # 1%: fine
    assert lab.should_rollback(96, 4, 100, 0, max_error_rate=0.05,
                               max_extra=0.03)          # 4% vs 0%
