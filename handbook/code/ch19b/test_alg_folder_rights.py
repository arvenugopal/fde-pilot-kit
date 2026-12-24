import random
from math import inf

import pytest

from alg_folder_rights import all_open, can_open

PARENT = {"root": None, "hr": "root", "pay.xlsx": "hr", "post.txt": "root"}


def test_examples():
    rules = {("root", "ana"): [(True, 0, inf)],
             ("hr", "ana"): [(False, 0, inf)],
             ("pay.xlsx", "ana"): [(True, 100, 200)]}

    def ana(item, now):
        return can_open("ana", item, now, PARENT, rules)
    assert ana("post.txt", 0)                    # from the root
    assert not ana("pay.xlsx", 99)               # hr says no
    assert ana("pay.xlsx", 100)                  # the special right
    assert not ana("pay.xlsx", 200)              # it has ended
    assert not can_open("bob", "post.txt", 0, PARENT, rules)
    assert all_open("ana", 100, PARENT, rules) == {
        "root", "post.txt", "pay.xlsx"}
    rules["post.txt", "ana"] = [(True, 0, inf), (False, 0, inf)]
    assert not ana("post.txt", 0)                # deny wins on one level
    with pytest.raises(KeyError):
        ana("nowhere", 0)


def test_random():
    for seed in range(500):
        rng = random.Random(seed)
        n = rng.randint(1, 8)
        parent = {str(i): None if i == 0 or rng.random() < 0.1
                  else str(rng.randrange(i)) for i in range(n)}
        rules = {}
        for _ in range(rng.randint(0, 10)):
            rule = (rng.random() < 0.5, rng.choice([-inf, rng.randint(0, 5)]),
                    rng.choice([inf, rng.randint(0, 9)]))
            key = str(rng.randrange(n)), rng.choice("ab")
            rules.setdefault(key, []).append(rule)
        for user in "ab":
            for now in range(10):
                opened = set()
                for item in parent:      # slow: go from the root down
                    path = [item]
                    while parent[path[-1]] is not None:
                        path.append(parent[path[-1]])
                    state = False
                    for level in reversed(path):
                        votes = {r[0] for r in rules.get((level, user), [])
                                 if r[1] <= now and now < r[2]}
                        if votes:
                            state = False not in votes
                    assert can_open(user, item, now, parent, rules) == state
                    if state:
                        opened.add(item)
                assert all_open(user, now, parent, rules) == opened, seed


def test_deep_tree():
    parent = {0: None} | {i: i - 1 for i in range(1, 50_000)}
    rules = {(0, "a"): [(True, 0, inf)]}
    assert can_open("a", 49_999, 0, parent, rules)
    assert len(all_open("a", 0, parent, rules)) == 50_000
