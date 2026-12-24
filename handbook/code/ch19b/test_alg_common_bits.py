import random
from functools import reduce
from itertools import combinations
from operator import and_

from alg_common_bits import best_and, cost_to_cover


def test_examples():
    assert best_and([2, 3, 5, 11], budget=5, k=2) == 10
    assert best_and([1, 2, 4, 8, 16], budget=10, k=3) == 8   # source S10
    assert best_and([8, 8], budget=0, k=2) == 8
    assert best_and([1, 2], budget=0, k=2) == 0
    assert best_and([7], budget=3, k=1) == 10
    assert best_and([0], budget=0, k=1) == 0


def test_a_yes_for_8_says_nothing_about_7():
    def cost(mask):
        return sum(sorted(cost_to_cover(n, mask) for n in [2, 3, 5, 11])[:2])
    assert (cost(8), cost(7)) == (3, 6)


def test_cost_is_the_smallest_step():
    for number in range(70):
        for mask in range(70):
            slow = next(add for add in range(200)
                        if (number + add) & mask == mask)
            assert cost_to_cover(number, mask) == slow


def spend(numbers, budget):
    """Slow: every way to spend at most `budget` single upgrades."""
    if len(numbers) == 0:
        yield ()
        return
    for add in range(budget + 1):
        for rest in spend(numbers[1:], budget - add):
            yield (numbers[0] + add, *rest)


def test_random_against_every_way_to_spend():
    for seed in range(600):
        rng = random.Random(seed)
        numbers = [rng.randint(0, 12) for _ in range(rng.randint(1, 4))]
        budget, k = rng.randint(0, 5), rng.randint(1, len(numbers))
        slow = max(reduce(and_, chosen) for new in spend(numbers, budget)
                   for chosen in combinations(new, k))
        assert best_and(numbers, budget, k) == slow, seed


def test_large():
    rng = random.Random(1)
    numbers = [rng.randint(1, 10**9) for _ in range(20_000)]
    assert best_and(numbers, 10**9, 10_000) > 0
