import random
from itertools import combinations, product

import alg_templates as t


def test_two_pointers():
    assert t.pair_with_sum([1, 3, 4, 8], 11) == (1, 3)
    assert t.pair_with_sum([], 1) is None
    assert t.pair_with_sum([5], 10) is None
    for seed in range(500):
        rng = random.Random(seed)
        n = sorted(rng.choices(range(-9, 10), k=rng.randint(0, 8)))
        want = rng.randint(-15, 15)
        possible = any(a + b == want for a, b in combinations(n, 2))
        got = t.pair_with_sum(n, want)
        assert (got is not None) == possible, seed
        if got:
            assert got[0] < got[1] and n[got[0]] + n[got[1]] == want


def test_group():
    assert t.group_by_letters(["ab", "c", "ba"]) == [["ab", "ba"], ["c"]]
    assert t.group_by_letters([]) == []


def test_first_true():
    for high in range(1, 40):
        for answer in range(1, high + 1):
            asked = []

            def works(x):
                asked.append(x)
                return x >= answer
            assert t.first_true(1, high, works) == answer
            assert len(asked) <= high.bit_length()


def slow_brackets_ok(text):
    text = "".join(c for c in text if c in "()[]{}")
    while True:
        shorter = text.replace("()", "").replace("[]", "").replace("{}", "")
        if shorter == text:
            return not text
        text = shorter


def test_brackets():
    assert t.first_bracket_error("{a: [1, (2)]}") is None
    assert t.first_bracket_error("(]") == 1
    assert t.first_bracket_error(")") == 0
    assert t.first_bracket_error("a(b[c]") == 1
    assert t.first_bracket_error("") is None
    for size in range(6):
        for chars in product("()[]x", repeat=size):
            text = "".join(chars)
            ok = t.first_bracket_error(text) is None
            assert ok == slow_brackets_ok(text), text


def random_graph(rng, names="abcdef", top=5):
    return {a: [(b, rng.randint(0, top)) for b in names
                if a != b and rng.random() < 0.3] for a in names}


def all_paths(graph, start, goal):
    stack = [([start], 0)]
    while stack:
        path, price = stack.pop()
        if path[-1] == goal:
            yield len(path) - 1, price
            continue
        for b, extra in graph.get(path[-1], []):
            if b not in path:
                stack.append((path + [b], price + extra))


def test_bfs_and_dijkstra():
    assert t.distances({}, "a") == {"a": 0}
    assert t.cheapest({}, "a", "a") == 0
    assert t.cheapest({}, "a", "b") is None
    for seed in range(300):
        graph = random_graph(random.Random(seed))
        plain = {a: [b for b, _ in out] for a, out in graph.items()}
        steps = t.distances(plain, "a")
        for goal in "abcdef":
            paths = list(all_paths(graph, "a", goal))
            assert steps.get(goal) == min((n for n, _ in paths),
                                          default=None)
            assert t.cheapest(graph, "a", goal) == min(
                (p for _, p in paths), default=None), (seed, goal)


def test_k_largest():
    for seed in range(500):
        rng = random.Random(seed)
        n = rng.choices(range(10), k=rng.randint(0, 12))
        k = rng.randint(0, 6)
        assert t.k_largest(iter(n), k) == sorted(n, reverse=True)[:k]


def test_range_sums():
    amounts = [5, -2, 7]
    questions = [(i, j) for i in range(4) for j in range(i, 4)]
    assert t.range_sums(amounts, questions) == [
        sum(amounts[i:j]) for i, j in questions]
    assert t.range_sums([], [(0, 0)]) == [0]


def test_areas():
    assert t.count_areas([]) == 0
    assert t.count_areas(["110", "001", "101"]) == 3
    for seed in range(300):
        rng = random.Random(seed)
        rows, cols = rng.randint(1, 4), rng.randint(1, 4)
        grid = ["".join(rng.choices("01", k=cols)) for _ in range(rows)]
        label = {(r, c): (r, c) for r in range(rows) for c in range(cols)
                 if grid[r][c] == "1"}
        changed = True
        while changed:                   # slow: spread the smallest label
            changed = False
            for r, c in label:
                for n in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
                    if n in label and label[n] < label[r, c]:
                        label[r, c] = label[n]
                        changed = True
        assert t.count_areas(grid) == len(set(label.values())), seed
