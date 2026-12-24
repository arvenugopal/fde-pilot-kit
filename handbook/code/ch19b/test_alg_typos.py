import random
from functools import cache

from alg_typos import edit_distance


def test_examples():
    # [region tests]
    assert edit_distance("schmit", "smith") == 3
    assert edit_distance("Müller", "Mueller") == 2
    assert edit_distance("", "abc") == edit_distance("abc", "") == 3
    # [end tests]
    assert edit_distance("same", "same") == 0


def slow(a, b):
    @cache
    def go(x, y):                        # the definition, letter by letter
        if not x or not y:
            return len(x) + len(y)
        if x[0] == y[0]:
            return go(x[1:], y[1:])
        return 1 + min(go(x[1:], y), go(x, y[1:]), go(x[1:], y[1:]))
    return go(a, b)


def test_random():
    for seed in range(1500):
        rng = random.Random(seed)
        a = "".join(rng.choices("abü", k=rng.randint(0, 7)))
        b = "".join(rng.choices("abü", k=rng.randint(0, 7)))
        assert edit_distance(a, b) == slow(a, b) == edit_distance(b, a), seed


def test_by_search():
    """A second reference: change the word step by step."""
    letters = "ab"
    for seed in range(60):
        rng = random.Random(seed)
        a = "".join(rng.choices(letters, k=rng.randint(0, 4)))
        b = "".join(rng.choices(letters, k=rng.randint(0, 4)))
        level, steps = {a}, 0
        while b not in level:
            more = set(level)
            for w in level:
                for i in range(len(w) + 1):
                    more |= {w[:i] + c + w[i:] for c in letters}
                    if i < len(w):
                        more.add(w[:i] + w[i+1:])
                        more |= {w[:i] + c + w[i+1:] for c in letters}
            level, steps = {w for w in more if len(w) <= 6}, steps + 1
        assert edit_distance(a, b) == steps, (a, b)
