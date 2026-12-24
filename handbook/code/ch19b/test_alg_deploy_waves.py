import random
from graphlib import CycleError, TopologicalSorter

import pytest

from alg_deploy_waves import deploy_waves, total_minutes


def test_examples():
    # [region tests]
    needs = {"web": ["api", "auth"], "api": ["db", "cache"],
             "auth": ["db"], "docs": []}
    assert deploy_waves(needs) == [
        ["cache", "db", "docs"], ["api", "auth"], ["web"]]
    with pytest.raises(ValueError, match="a -> b -> a"):
        deploy_waves({"a": ["b"], "b": ["a"], "c": ["a"]})
    # [end tests]
    assert deploy_waves({}) == []
    with pytest.raises(ValueError, match="a -> a"):
        deploy_waves({"a": ["a"]})
    assert deploy_waves({"a": ["b", "b"]}) == [["b"], ["a"]]
    minutes = {"web": 1, "api": 5, "auth": 2, "db": 4, "cache": 1, "docs": 3}
    assert total_minutes(needs, minutes) == 10
    assert total_minutes({}, {}) == 0


def longest(needs, minutes, name):
    return minutes[name] + max(
        (longest(needs, minutes, x) for x in needs.get(name, [])), default=0)


def test_random_against_standard_library():
    cycles = 0
    for seed in range(1000):
        rng = random.Random(seed)
        names = "abcdef"[:rng.randint(1, 6)]
        needs = {a: [b for b in names if rng.random() < 0.18]
                 for a in names if rng.random() < 0.9}
        sorter = TopologicalSorter(needs)
        try:
            sorter.prepare()
        except CycleError:
            cycles += 1
            with pytest.raises(ValueError) as error:
                deploy_waves(needs)
            path = str(error.value).removeprefix("cycle: ").split(" -> ")
            assert path[0] == path[-1] and len(path) > 1
            assert len(set(path)) == len(path) - 1
            assert all(b in needs[a] for a, b in zip(path, path[1:])), seed
            continue
        want = []
        while sorter.is_active():
            ready = sorter.get_ready()
            want.append(sorted(ready))
            sorter.done(*ready)
        assert deploy_waves(needs) == want, seed
        minutes = {n: rng.randint(1, 9) for n in names}
        everyone = set(needs) | {x for v in needs.values() for x in v}
        assert total_minutes(needs, minutes) == max(
            (longest(needs, minutes, n) for n in everyone), default=0)
    assert 200 < cycles < 800


def test_long_chain():
    n = 100_000
    waves = deploy_waves({i: [i + 1] for i in range(n)})
    assert len(waves) == n + 1
