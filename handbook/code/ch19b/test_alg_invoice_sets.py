import random
from itertools import combinations

from alg_invoice_sets import matching_sets


def test_examples():
    amounts = [200, 300, 500, 100]
    assert matching_sets(amounts, 600) == [[0, 1, 3], [2, 3]]
    assert matching_sets(amounts, 50) == []
    assert matching_sets(amounts, 0) == matching_sets([], 5) == []
    assert matching_sets([5, 5], 5) == [[0], [1]]     # equal amounts


def test_random():
    for seed in range(1000):
        rng = random.Random(seed)
        amounts = [rng.randint(1, 9) for _ in range(rng.randint(0, 9))]
        payment = rng.randint(0, 25)
        slow = sorted(list(c) for size in range(1, len(amounts) + 1)
                      for c in combinations(range(len(amounts)), size)
                      if sum(amounts[i] for i in c) == payment)
        assert matching_sets(amounts, payment) == slow, seed


def test_twenty_invoices():
    assert len(matching_sets([1] * 20, 10)) == 184_756
