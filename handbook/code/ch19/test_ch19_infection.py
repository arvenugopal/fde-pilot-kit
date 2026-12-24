import random

import pytest

from ch19_infection import (days_until_all_infected, infection_day,
                            infection_day_with_doors, last_sick_day,
                            spread_strains, state_after, state_from_days)


def test_stage1():
    # [region test1]
    assert days_until_all_infected(["XHH",
                                    "HHH"]) == 3
    assert days_until_all_infected(["XHHHX"]) == 2     # two sources
    assert days_until_all_infected(["X.H"]) is None    # a gap
    assert days_until_all_infected(["HH"]) is None     # no source
    assert days_until_all_infected(["XX"]) == 0
    assert days_until_all_infected([]) == 0            # empty grid
    # [end test1]
    assert days_until_all_infected([""]) == 0
    assert days_until_all_infected(["..", ".."]) == 0


def test_stage2():
    # [region test2]
    assert days_until_all_infected(["XMH",
                                    "HHH"]) == 4       # walk around M
    assert days_until_all_infected(["XMH"]) is None    # M blocks
    assert days_until_all_infected(["XM"]) == 0        # M does not count
    # [end test2]


def test_stage3():
    # [region test3]
    start = ["XHHH"]
    want = ["XHHH", "XXHH", "RXXH", "RRXX", "RRRX", "RRRR", "RRRR"]
    for days, row in enumerate(want):
        assert state_after(start, days, sick_days=2) == [row]
    assert last_sick_day(start, sick_days=2) == 5
    # [end test3]
    assert state_after(["XH"], 1, 1) == ["RX"]
    assert state_after(["HH"], 5, 1) == ["HH"]
    assert state_after([], 5, 1) == []
    assert last_sick_day(["HH"], 3) == 0
    for bad in ((-1, 1), (1, 0)):
        with pytest.raises(ValueError):
            state_after(["X"], *bad)


def test_stage4():
    # [region test4]
    assert spread_strains(["aHHHb"]) == ["aaabb"]      # tie in the middle
    assert spread_strains(["bHHHa"]) == ["bbaaa"]      # same tie, mirrored
    assert spread_strains(["bHHMa"]) == ["bbbMa"]
    # [end test4]


# ---------- slow reference: scan the whole grid every day ----------
def slow_step(cells, age, sick_days):
    """One day. `age` holds how many days each person has been sick."""
    new_cells, new_age = dict(cells), dict(age)
    for (r, c), person in cells.items():
        if person == "H":
            for near in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if cells.get(near) == "X":
                    new_cells[r, c] = "X"
                    new_age[r, c] = 0
        elif person == "X":
            new_age[r, c] = age[r, c] + 1
            if new_age[r, c] >= sick_days:
                new_cells[r, c] = "R"
    return new_cells, new_age


def random_grid(rng, letters):
    rows, cols = rng.randint(1, 6), rng.randint(1, 6)
    return ["".join(rng.choice(letters) for _ in range(cols))
            for _ in range(rows)]


def test_random_against_slow_reference():
    for seed in range(300):
        rng = random.Random(seed)
        grid = random_grid(rng, "HHHHHXM..")
        sick_days = rng.randint(1, 4)
        cells = {(r, c): p for r, row in enumerate(grid)
                 for c, p in enumerate(row)}
        age = {cell: 0 for cell, p in cells.items() if p == "X"}
        first = {cell: 0 for cell in age}
        for day in range(45):
            rows = ["".join(cells[r, c] for c in range(len(row)))
                    for r, row in enumerate(grid)]
            assert state_after(grid, day, sick_days) == rows
            assert state_from_days(grid, day, sick_days) == rows
            sick = any("X" in row for row in rows)
            assert sick == (day < last_sick_day(grid, sick_days))
            for cell, p in cells.items():
                if p == "X":
                    first.setdefault(cell, day)
            cells, age = slow_step(cells, age, sick_days)
        assert infection_day(grid) == first
        healthy = any(p == "H" for p in cells.values())
        want = None if healthy else max(first.values(), default=0)
        assert days_until_all_infected(grid) == want


def test_strains_random():
    for seed in range(300):
        rng = random.Random(seed)
        grid = random_grid(rng, "HHHHHabcM.")
        cells = {(r, c): p for r, row in enumerate(grid)
                 for c, p in enumerate(row)}
        for _ in range(40):
            old = dict(cells)
            for (r, c), person in old.items():
                near = [old.get(n, ".") for n in
                        ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))]
                strains = [p for p in near if p.islower()]
                if person == "H" and strains:
                    cells[r, c] = min(strains)
        assert spread_strains(grid) == [
            "".join(cells[r, c] for c in range(len(row)))
            for r, row in enumerate(grid)]


def test_doors():
    assert infection_day_with_doors(["XHH"], {(0, 1): 5}) == {
        (0, 0): 0, (0, 1): 5, (0, 2): 6}
    for seed in range(300):
        rng = random.Random(seed)
        grid = random_grid(rng, "HHHHHXM..")
        opens = {(r, c): rng.randint(0, 12) for r, row in enumerate(grid)
                 for c in range(len(row)) if rng.random() < 0.3}
        got = infection_day_with_doors(grid, opens)
        if not any(opens.values()):
            assert got == infection_day(grid)
        # slow: day by day over the whole grid
        sick = {(r, c): 0 for r, row in enumerate(grid)
                for c, p in enumerate(row) if p == "X"}
        for day in range(1, 60):
            new = {(r, c) for r, row in enumerate(grid)
                   for c, p in enumerate(row)
                   if p == "H" and (r, c) not in sick
                   and opens.get((r, c), 0) <= day
                   and any(n in sick for n in ((r + 1, c), (r - 1, c),
                                               (r, c + 1), (r, c - 1)))}
            sick |= {cell: day for cell in new}
        assert got == sick


def test_big_grid_is_fast():
    grid = ["X" + "H" * 499] + ["H" * 500] * 499
    assert days_until_all_infected(grid) == 998
