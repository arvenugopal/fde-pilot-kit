import random

import pytest

from alg_stable_calls import longest_run, longest_run_stream


def test_examples():
    for run in (longest_run, longest_run_stream):
        # [region tests]
        codes = [200, 500, 200, 503, 200, 200, 200]
        assert run(codes, allowed=1) == (2, 5)      # positions 2 to 6
        assert run(codes, allowed=0) == (4, 3)
        assert run([], 1) == run([500, 500], 0) == (0, 0)
        # [end tests]
        assert run(codes, allowed=9) == (0, 7)
        with pytest.raises(ValueError):
            run([200], allowed=-1)


# [region slow]
def slow(codes, allowed):
    best = (0, 0)
    for start in range(len(codes)):
        for end in range(start + 1, len(codes) + 1):
            failures = sum(code >= 500 for code in codes[start:end])
            if failures <= allowed and end - start > best[1]:
                best = (start, end - start)
    return best


def test_random():
    for seed in range(1000):
        rng = random.Random(seed)
        codes = rng.choices([200, 404, 500], k=rng.randint(0, 10))
        allowed = rng.randint(0, 3)
        want = slow(codes, allowed)
        assert longest_run(codes, allowed) == want, (seed, codes, allowed)
        assert longest_run_stream(iter(codes), allowed) == want, seed
# [end slow]


def test_large():
    codes = [500 if i % 7 == 0 else 200 for i in range(1_000_000)]
    assert longest_run(codes, 2) == longest_run_stream(codes, 2) == (1, 20)
