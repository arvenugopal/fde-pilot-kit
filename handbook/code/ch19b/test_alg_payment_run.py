import random

from alg_payment_run import count_runs, find_run


def test_examples():
    # [region tests]
    amounts = [120, 80, -30, 250, 100]                # -30 is a credit note
    assert find_run(amounts, 300) == (1, 4)           # 80 - 30 + 250
    assert find_run(amounts, 999) is None
    assert find_run([], 0) is None                    # no empty run
    # [end tests]
    assert find_run([0], 0) == (0, 1)
    assert count_runs([10, -10, 10], 10) == 3


def test_random():
    for seed in range(1500):
        rng = random.Random(seed)
        amounts = [rng.randint(-4, 4) for _ in range(rng.randint(0, 10))]
        payment = rng.randint(-6, 6)
        runs = [(start, end) for end in range(1, len(amounts) + 1)
                for start in range(end)
                if sum(amounts[start:end]) == payment]
        got = find_run(amounts, payment)
        assert got == (runs[0] if runs else None), seed
        assert count_runs(amounts, payment) == len(runs), seed


def test_large():
    amounts = [1] * 300_000
    assert find_run(amounts, 300_000) == (0, 300_000)
    assert count_runs(amounts, 1_000) == 299_001
