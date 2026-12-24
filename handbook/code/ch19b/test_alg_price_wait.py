import random

from alg_price_wait import days_until_higher


def test_examples():
    # [region tests]
    assert days_until_higher([7, 4, 5, 3, 9]) == [4, 1, 2, 1, None]
    assert days_until_higher([5, 5, 6]) == [2, 1, None]   # equal: wait
    assert days_until_higher([3, 2, 1]) == [None, None, None]
    # [end tests]
    assert days_until_higher([]) == []


def test_random_and_large():
    for seed in range(1000):
        rng = random.Random(seed)
        prices = rng.choices(range(6), k=rng.randint(0, 10))
        slow = [next((j - i for j in range(i + 1, len(prices))
                      if prices[j] > prices[i]), None)
                for i in range(len(prices))]
        assert days_until_higher(prices) == slow, seed
    n = 200_000
    falling = list(range(n, 0, -1)) + [n + 1]
    assert days_until_higher(falling)[0] == n
