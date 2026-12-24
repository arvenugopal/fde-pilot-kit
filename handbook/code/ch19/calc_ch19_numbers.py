"""Checks the numbers that the text of chapter 19 uses."""
import contextlib
import random

import ch19_lru_final
from ch19_rate_limiter import SECOND
from ch19_stack_trace import to_events_smooth
from test_ch19_lru import run_threads


def without_lock(runs=20):
    """The thread test of the LRU cache, but the lock does nothing."""
    broken = 0
    for _ in range(runs):
        cache = ch19_lru_final.LRUCache(60)
        cache._lock = contextlib.nullcontext()

        def work(n):
            rng = random.Random(n)
            for _ in range(3000):
                key = str(rng.randint(0, 30))
                if rng.random() < 0.5:
                    cache.put(key, bytes(rng.randint(0, 9)), ttl=0.0005)
                else:
                    cache.get(key)

        errors = run_threads(work)
        real = sum(e.size for e in cache._data.values())
        broken += bool(errors) or cache._stats.used_bytes != real
    return broken, runs


def trace(samples, n):
    """Print the table of Problem 7, straight from the definition."""
    paths = {tuple(st[:d + 1]) for _, st in samples for d in range(len(st))}
    have = {p: 0 for p in paths}
    miss = {p: 0 for p in paths}
    events = list(to_events_smooth(samples, n))
    for i, (time, stack) in enumerate(samples):
        for p in paths:
            there = tuple(stack[:len(p)]) == p
            have[p] = have[p] + 1 if there else 0
            miss[p] = 0 if there else miss[p] + 1
        stamp = samples[i - n + 1][0] if i >= n - 1 else None
        new = [e for e in events if e[0] == stamp]
        print("  sample", time, stack, "present",
              {"/".join(p): c for p, c in sorted(have.items()) if c},
              "missing",
              {"/".join(p): c for p, c in sorted(miss.items()) if c},
              "events", new)


if __name__ == "__main__":
    series = [without_lock()[0] for _ in range(8)]
    print("thread test without the lock, failed runs in 8 series of 20:",
          series, "passed:", 160 - sum(series), "of 160")
    # sliding log memory: 1 million users, 100 timestamps, 8 bytes each
    print("sliding log:", 1_000_000 * 100 * 8 / 1e6, "MB raw numbers")
    # one token bucket: two numbers of 8 bytes for each user
    print("token bucket:", 1_000_000 * 2 * 8 / 1e6, "MB raw numbers")
    # token bucket: capacity 20, 10 tokens a second
    print("most in any 1 s:", 20 + 10 * 1, " in any 60 s:", 20 + 10 * 60)
    print("delivery:", 60 * 30, 50 * 30, 30 * 30 + 20 * 45,
          30 * 30 + 10 * 45, 30 * 30 + 10 * 45 - (30 * 30 + 20 * 45))
    print("3 min at 33 cents, 150%:", 3 * 33 * 150 / 100)
    print("bytes:", len("Köln"), len("Köln".encode()), len("😀".encode()))
    print("grid 500 x 500:", 500 * 500, "cells, last day", 499 + 499)
    print("trace, n = 2:")
    trace([(10, ["A", "B"]), (20, ["A", "C"]), (30, ["A", "C"]),
           (40, []), (50, [])], 2)
    print("units of a full bucket Limit(20, 10):", 20 * SECOND)
    print("exact numbers in Lua up to 2**53 =", 2**53,
          "so capacity * period_s below", 2**53 // 10**6)
