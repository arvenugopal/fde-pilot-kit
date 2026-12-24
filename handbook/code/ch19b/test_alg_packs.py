import random
from itertools import combinations_with_replacement

import pytest

from alg_packs import fewest_packs, smallest_total


def test_examples():
    # [region tests]
    assert fewest_packs([1, 10, 25], 30) == [10, 10, 10]
    assert fewest_packs([6, 10], 23) is None
    assert fewest_packs([6, 10], 0) == []
    # [end tests]
    assert fewest_packs([], 5) is None
    # [region leasttests]
    assert smallest_total([6, 10], 23) == 24
    assert smallest_total([6, 10], 26) == 26
    # [end leasttests]
    with pytest.raises(ValueError):
        fewest_packs([0, 5], 10)


def test_random():
    for seed in range(400):
        rng = random.Random(seed)
        sizes = rng.sample(range(1, 10), k=rng.randint(1, 3))
        quantity = rng.randint(0, 20)
        want = None
        for count in range(quantity + 1):        # slow: try all choices
            if any(sum(packs) == quantity for packs in
                   combinations_with_replacement(sizes, count)):
                want = count
                break
        got = fewest_packs(sizes, quantity)
        assert (None if got is None else len(got)) == want, seed
        if got is not None:
            assert sum(got) == quantity and set(got) <= set(sizes)
        total = quantity
        while fewest_packs(sizes, total) is None:
            total += 1
        assert smallest_total(sizes, quantity) == total, seed


def test_large():
    assert len(fewest_packs([1, 7, 50], 100_000)) == 2_000
