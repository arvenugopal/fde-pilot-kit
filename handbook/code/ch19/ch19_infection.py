"""Infection on a grid, in stages."""
import heapq
from collections import deque
from collections.abc import Iterator

# [region stage1]
HEALTHY, INFECTED, IMMUNE = "H", "X", "M"
RECOVERED, EMPTY = "R", "."
Cell = tuple[int, int]


def neighbours(grid: list[str], cell: Cell) -> Iterator[Cell]:
    row, col = cell
    for r, c in ((row - 1, col), (row + 1, col),
                 (row, col - 1), (row, col + 1)):
        if 0 <= r < len(grid) and 0 <= c < len(grid[r]):
            yield r, c


def infection_day(grid: list[str]) -> dict[Cell, int]:
    """For each person who gets infected: on which day."""
    day = {(r, c): 0 for r, row in enumerate(grid)
           for c, state in enumerate(row) if state == INFECTED}
    queue = deque(day)                       # all sources at once
    while queue:
        cell = queue.popleft()
        for near in neighbours(grid, cell):
            r, c = near
            if grid[r][c] == HEALTHY and near not in day:
                day[near] = day[cell] + 1
                queue.append(near)
    return day


def days_until_all_infected(grid: list[str]) -> int | None:
    """None if some healthy person is never reached."""
    day = infection_day(grid)
    people = sum(row.count(HEALTHY) + row.count(INFECTED)
                 for row in grid)
    if len(day) < people:
        return None
    return max(day.values(), default=0)
# [end stage1]


# [region stage3]
def state_after(grid: list[str], days: int, sick_days: int) -> list[str]:
    """The grid after `days` days. People recover after `sick_days`."""
    if days < 0 or sick_days < 1:
        raise ValueError("days >= 0 and sick_days >= 1 are needed")
    state = {(r, c): person for r, row in enumerate(grid)
             for c, person in enumerate(row)}
    left = {cell: sick_days for cell, person in state.items()
            if person == INFECTED}           # days until recovery
    for _ in range(days):
        if not left:
            break                            # nothing can change now
        # 1. Who gets infected today? Look only at the old state.
        new = {near for cell in left for near in neighbours(grid, cell)
               if state[near] == HEALTHY}
        # 2. People who were sick this morning get one day better.
        for cell in list(left):
            left[cell] -= 1
            if left[cell] == 0:
                del left[cell]
                state[cell] = RECOVERED
        # 3. Now write the new infections.
        for cell in new:
            state[cell] = INFECTED
            left[cell] = sick_days
    return ["".join(state[r, c] for c in range(len(row)))
            for r, row in enumerate(grid)]
# [end stage3]


# [region formula]
def last_sick_day(grid: list[str], sick_days: int) -> int:
    """First day on which nobody is sick any more."""
    day = infection_day(grid)
    return max(day.values()) + sick_days if day else 0
# [end formula]


def state_from_days(grid: list[str], days: int,
                    sick_days: int) -> list[str]:
    day = infection_day(grid)

    def look(cell: Cell, person: str) -> str:
        if cell not in day or day[cell] > days:
            return person
        sick = days < day[cell] + sick_days
        return INFECTED if sick else RECOVERED

    return ["".join(look((r, c), p) for c, p in enumerate(row))
            for r, row in enumerate(grid)]


# [region stage4]
def spread_strains(grid: list[str]) -> list[str]:
    """Small letters are strains. On the same day, "a" beats "b"."""
    owner = {(r, c): person for r, row in enumerate(grid)
             for c, person in enumerate(row)}
    front = [cell for cell, person in owner.items()
             if person.islower()]
    while front:
        claims: dict[Cell, str] = {}         # who wants which cell today
        for cell in front:
            for near in neighbours(grid, cell):
                if owner[near] == HEALTHY:
                    strain = owner[cell]
                    claims[near] = min(strain, claims.get(near, strain))
        owner.update(claims)                 # all changes at once
        front = list(claims)
    return ["".join(owner[r, c] for c in range(len(row)))
            for r, row in enumerate(grid)]
# [end stage4]


# [region doors]
def infection_day_with_doors(grid: list[str],
                             opens: dict[Cell, int]) -> dict[Cell, int]:
    """A cell in `opens` cannot be entered before that day."""
    heap = [(0, (r, c)) for r, row in enumerate(grid)
            for c, person in enumerate(row) if person == INFECTED]
    heapq.heapify(heap)
    day: dict[Cell, int] = {}
    while heap:
        today, cell = heapq.heappop(heap)
        if cell in day:
            continue                         # reached earlier already
        day[cell] = today
        for near in neighbours(grid, cell):
            r, c = near
            if grid[r][c] == HEALTHY and near not in day:
                arrive = max(today + 1, opens.get(near, 0))
                heapq.heappush(heap, (arrive, near))
    return day
# [end doors]
