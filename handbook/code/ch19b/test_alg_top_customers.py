import random

from alg_top_customers import merge_logs, top_customers


def test_top_examples():
    # [region tests]
    orders = [("Kern", 500), ("Adler", 900), ("Kern", 600),
              ("Blume", 900), ("Adler", -100)]            # a refund
    assert top_customers(orders, 2) == [("Kern", 1100), ("Blume", 900)]
    assert top_customers([], 3) == top_customers(orders, 0) == []
    assert top_customers([("b", 1), ("a", 1)], 1) == [("a", 1)]    # a tie
    # [end tests]
    assert top_customers(orders, 9) == [
        ("Kern", 1100), ("Blume", 900), ("Adler", 800)]


def test_top_random():
    for seed in range(500):
        rng = random.Random(seed)
        orders = [(rng.choice("abcdefg"), rng.randint(-3, 9))
                  for _ in range(rng.randint(0, 15))]
        names = sorted({name for name, _ in orders})
        slow = [(n, sum(c for m, c in orders if m == n)) for n in names]
        slow.sort(key=lambda x: x[1], reverse=True)       # stable
        k = rng.randint(0, 8)
        assert top_customers(iter(orders), k) == slow[:k], seed


def test_merge():
    # [region mergetests]
    a = [(1, "a1"), (4, "a2")]
    b = [(1, "b1"), (2, "b2"), (9, "b3")]
    assert list(merge_logs([a, [], b])) == [
        (1, "a1"), (1, "b1"), (2, "b2"), (4, "a2"), (9, "b3")]
    # [end mergetests]
    assert list(merge_logs([])) == []
    for seed in range(500):
        rng = random.Random(seed)
        logs = []
        for name in "xyz"[:rng.randint(0, 3)]:
            times = sorted(rng.choices(range(6), k=rng.randint(0, 6)))
            logs.append([(t, f"{name}{i}") for i, t in enumerate(times)])
        want = sorted((e for log in logs for e in log), key=lambda e: e[0])
        got = list(merge_logs([iter(log) for log in logs]))
        assert got == want, seed


def test_merge_is_lazy():
    def endless(step):
        time = 0
        while True:
            yield time, str(step)
            time += step
    stream = merge_logs([endless(2), endless(3)])
    assert [next(stream)[0] for _ in range(6)] == [0, 0, 2, 3, 4, 6]
