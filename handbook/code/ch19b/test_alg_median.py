import random
from statistics import median

import pytest

from alg_median import RunningMedian


def test_examples():
    stream = RunningMedian()
    with pytest.raises(ValueError):
        stream.median()
    got = []
    for value in [5, 2, 9, 4]:
        stream.add(value)
        got.append(stream.median())
    assert got == [5, 3.5, 5, 4.5]


def test_random():
    for seed in range(1000):
        rng = random.Random(seed)
        stream, seen = RunningMedian(), []
        for _ in range(rng.randint(1, 25)):
            value = rng.randint(-6, 6)
            stream.add(value)
            seen.append(value)
            assert stream.median() == median(seen), (seed, seen)


def test_large():
    stream = RunningMedian()
    for value in range(200_001):
        stream.add(value)
    assert stream.median() == 100_000
