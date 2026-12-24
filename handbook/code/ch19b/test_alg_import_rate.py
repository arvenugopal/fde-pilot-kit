import random

from alg_import_rate import lowest_rate, minutes_needed


def test_examples():
    # [region tests]
    assert lowest_rate([30, 11, 23, 4, 20], minutes=8) == 15
    assert lowest_rate([30, 11, 23, 4, 20], minutes=4) is None
    assert lowest_rate([10], minutes=1_000) == 1
    assert lowest_rate([10**12], minutes=7) == 142_857_142_858
    # [end tests]
    assert lowest_rate([30, 11, 23, 4, 20], minutes=5) == 30
    assert lowest_rate([], minutes=0) == 1            # nothing to do
    assert lowest_rate([0, 0], minutes=0) == 1


def test_random():
    for seed in range(1500):
        rng = random.Random(seed)
        documents = [rng.randint(0, 15) for _ in range(rng.randint(0, 5))]
        minutes = rng.randint(0, 20)

        def simulate(rate):              # slow: minute by minute
            left, used = list(documents), 0
            while any(left):
                i = next(i for i, n in enumerate(left) if n)
                left[i] = max(0, left[i] - rate)
                used += 1
            return used

        slow = next((r for r in range(1, 17) if simulate(r) <= minutes),
                    None)
        assert lowest_rate(documents, minutes) == slow, seed
        assert minutes_needed(documents, 4) == simulate(4)
