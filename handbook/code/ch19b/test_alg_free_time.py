import random
from itertools import combinations, permutations

import pytest

from alg_free_time import free_time, merge, most_bookings, servers_needed


def test_examples():
    # [region tests]
    #          13:00-14:00  9:00-10:00  9:30-11:00  16:00-19:00
    bookings = [(780, 840), (540, 600), (570, 660), (960, 1140)]
    assert merge(bookings) == [(540, 660), (780, 840), (960, 1140)]
    assert free_time(bookings, 480, 1080, at_least=90) == [
        (660, 780), (840, 960)]             # the hour from 8:00 is too short
    assert free_time([], 480, 1080) == [(480, 1080)]
    assert free_time([(0, 1440)], 480, 1080) == []
    # [end tests]
    assert merge([(1, 2), (2, 3), (1, 1)]) == [(1, 3)]     # they touch
    with pytest.raises(ValueError):
        merge([(5, 4)])


def test_servers_examples():
    # [region servertests]
    assert servers_needed([(0, 30), (5, 10), (15, 20)]) == 2
    assert servers_needed([(0, 10), (10, 20)]) == 1   # one after the other
    # [end servertests]
    assert servers_needed([]) == 0


def test_random():
    for seed in range(1500):
        rng = random.Random(seed)
        slots = []
        for _ in range(rng.randint(0, 6)):
            start = rng.randint(0, 20)
            slots.append((start, start + rng.randint(0, 6)))
        opens = rng.randint(0, 12)
        closes = opens + rng.randint(0, 14)
        at_least = rng.randint(1, 3)
        # slow: look at every single minute
        busy = [sum(a <= m < b for a, b in slots) for m in range(30)]
        gaps, m = [], opens
        while m < closes:
            end = m
            while end < closes and not busy[end]:
                end += 1
            if end - m >= at_least:
                gaps.append((m, end))
            m = end + 1
        assert free_time(slots, opens, closes, at_least) == gaps, seed
        assert servers_needed(slots) == max(busy), seed
        merged = merge(slots)
        assert [any(a <= m < b for a, b in merged) for m in range(30)] == [
            b > 0 for b in busy]
        assert all(x[1] < y[0] for x, y in zip(merged, merged[1:]))


def test_most_bookings():
    day = [(540, 1020), (600, 660), (650, 670), (660, 720), (780, 840)]
    assert most_bookings(day) == [(600, 660), (660, 720), (780, 840)]
    assert most_bookings([]) == []
    assert most_bookings([(5, 5), (3, 5)]) == [(3, 5), (5, 5)]
    for seed in range(1000):
        rng = random.Random(seed)
        slots = []
        for _ in range(rng.randint(0, 7)):
            start = rng.randint(0, 12)
            slots.append((start, start + rng.randint(0, 5)))
        slow = 0                         # try every choice of slots
        for size in range(len(slots) + 1):
            for some in combinations(sorted(slots), size):
                if all(a[1] <= b[0] for a, b in zip(some, some[1:])):
                    slow = size
        got = most_bookings(slots)
        assert len(got) == slow, (seed, slots)
        assert all(a[1] <= b[0] for a, b in zip(got, got[1:]))


def test_shortest_job_first_has_the_lowest_total_wait():
    def total_wait(jobs):
        return sum(sum(jobs[:i]) for i in range(len(jobs)))
    for seed in range(200):
        rng = random.Random(seed)
        jobs = [rng.randint(1, 9) for _ in range(rng.randint(1, 6))]
        assert total_wait(sorted(jobs)) == min(
            total_wait(order) for order in permutations(jobs))
