"""The shortest way for a robot through a warehouse."""
from collections import deque

# [region solution]
Cell = tuple[int, int]                   # (row, column)


def neighbours(grid: list[str], cell: Cell) -> list[Cell]:
    row, col = cell
    around = [(row - 1, col), (row, col + 1), (row + 1, col), (row, col - 1)]
    return [(r, c) for r, c in around
            if 0 <= r < len(grid) and 0 <= c < len(grid[r])]


def shortest_route(grid: list[str], start: Cell, goal: Cell
                   ) -> list[Cell] | None:
    """'#' is a shelf, everything else is floor."""
    if "#" in (grid[start[0]][start[1]], grid[goal[0]][goal[1]]):
        return None
    came_from: dict[Cell, Cell | None] = {start: None}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        if cell == goal:
            break
        for near in neighbours(grid, cell):
            if grid[near[0]][near[1]] != "#" and near not in came_from:
                came_from[near] = cell
                queue.append(near)
    if goal not in came_from:
        return None
    route: list[Cell] = []
    step: Cell | None = goal
    while step is not None:              # walk back to the start
        route.append(step)
        step = came_from[step]
    return route[::-1]
# [end solution]


# [region passes]
def fewest_steps(grid: list[str], start: Cell, goal: Cell,
                 passes: int) -> int | None:
    """The robot may cross at most `passes` shelf cells."""
    queue = deque([(start, passes, 0)])
    seen = {(start, passes)}             # the state is cell AND passes left
    while queue:
        cell, left, steps = queue.popleft()
        if cell == goal:
            return steps
        for near in neighbours(grid, cell):
            now_left = left - (grid[near[0]][near[1]] == "#")
            if now_left >= 0 and (near, now_left) not in seen:
                seen.add((near, now_left))
                queue.append((near, now_left, steps + 1))
    return None
# [end passes]
