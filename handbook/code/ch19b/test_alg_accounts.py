import random

from alg_accounts import Groups, group_accounts


def test_examples():
    # [region tests]
    accounts = {
        "A1": ["mail:eva@x.de", "tel:111"],
        "A2": ["mail:e.kern@y.de"],
        "A3": ["tel:111", "mail:e.kern@y.de"],     # joins A1 and A2
        "A4": ["mail:tom@z.de"],
        "A5": []}
    assert group_accounts(accounts) == [["A1", "A2", "A3"], ["A4"], ["A5"]]
    # [end tests]
    assert group_accounts({}) == []
    assert group_accounts({"X": ["tel:1", "tel:1"]}) == [["X"]]


def test_random():
    for seed in range(1000):
        rng = random.Random(seed)
        accounts = {f"A{i}": rng.choices("pqrstuvw", k=rng.randint(0, 2))
                    for i in range(rng.randint(0, 8))}
        groups = [({name}, set(c)) for name, c in accounts.items()]
        changed = True
        while changed:                   # slow: join any two that share
            changed = False
            for i in range(len(groups)):
                for j in range(i + 1, len(groups)):
                    if groups[i][1] & groups[j][1]:
                        a, b = groups[i], groups.pop(j)
                        groups[i] = (a[0] | b[0], a[1] | b[1])
                        changed = True
                        break
                if changed:
                    break
        want = sorted(sorted(g) for g, _ in groups)
        assert group_accounts(accounts) == want, seed


def test_long_chain_stays_fast():
    n = 200_000
    accounts = {f"{i:06}": [f"t{i}", f"t{i + 1}"] for i in range(n)}
    assert len(group_accounts(accounts)[0]) == n


def test_depth_is_small():
    groups = Groups()
    for i in range(1024):
        groups.join("0", str(i))
    assert len({groups.find(str(i)) for i in range(1024)}) == 1
