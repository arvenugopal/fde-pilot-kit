import random
from itertools import combinations

from alg_robot import fewest_steps, neighbours, shortest_route

def test_examples():
    # [region tests]
    grid = ["..#.", ".##.", "...."]
    route = shortest_route(grid, (0, 0), (0, 3))
    assert route == [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (2, 3),
                     (1, 3), (0, 3)]
    assert shortest_route(grid, (0, 0), (0, 0)) == [(0, 0)]
    assert shortest_route([".#."], (0, 0), (0, 2)) is None
    # [end tests]
    assert shortest_route(grid, (0, 0), (0, 2)) is None    # goal is a shelf
    # [region passtests]
    assert fewest_steps(grid, (0, 0), (0, 3), passes=0) == 7
    assert fewest_steps(grid, (0, 0), (0, 3), passes=1) == 3
    # [end passtests]


def all_steps(grid, start, goal):
    """Slow: try every way that visits no cell twice."""
    best = None
    stack = [(start,)]
    while stack:
        way = stack.pop()
        if way[-1] == goal:
            if best is None or len(way) - 1 < best:
                best = len(way) - 1
            continue
        for near in neighbours(grid, way[-1]):
            if near not in way and grid[near[0]][near[1]] != "#":
                stack.append(way + (near,))
    return best


def test_random():
    for seed in range(400):
        rng = random.Random(seed)
        rows, cols = rng.randint(1, 4), rng.randint(1, 4)
        cells = [(r, c) for r in range(rows) for c in range(cols)]
        shelves = {c for c in cells if rng.random() < 0.4}
        start = rng.choice(cells)
        goal = rng.choice(cells)
        shelves.discard(start)

        def draw(walls):
            return ["".join("#" if (r, c) in walls else "."
                            for c in range(cols)) for r in range(rows)]
        grid = draw(shelves)
        want = None if goal in shelves else all_steps(grid, start, goal)
        route = shortest_route(grid, start, goal)
        assert (len(route) - 1 if route else None) == want, seed
        if route:
            assert route[0] == start and route[-1] == goal
            assert not shelves & set(route)
            assert all(b in neighbours(grid, a)
                       for a, b in zip(route, route[1:]))
        passes = rng.randint(0, 2)
        answers = []
        for n in range(min(passes, len(shelves)) + 1):
            for gone in combinations(sorted(shelves), n):
                g = shortest_route(draw(shelves - set(gone)), start, goal)
                if g:
                    answers.append(len(g) - 1)
        assert fewest_steps(grid, start, goal, passes) == min(
            answers, default=None), seed


def test_large():
    grid = ["." * 700] * 700
    assert len(shortest_route(grid, (0, 0), (699, 699))) == 1399
