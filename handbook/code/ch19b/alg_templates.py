"""Short templates for the patterns of the algorithm round."""
import heapq
from collections import defaultdict, deque
from itertools import accumulate


# [region two]
def pair_with_sum(numbers: list[int], target: int) -> tuple | None:
    left, right = 0, len(numbers) - 1    # numbers are sorted
    while left < right:
        total = numbers[left] + numbers[right]
        if total == target:
            return left, right
        if total < target:
            left += 1                    # too small: we need more
        else:
            right -= 1                   # too big: we need less
    return None
# [end two]


# [region count]
def group_by_letters(words: list[str]) -> list[list[str]]:
    groups: dict[str, list[str]] = defaultdict(list)
    for word in words:
        key = "".join(sorted(word))      # the same key means "same group"
        groups[key].append(word)
    return list(groups.values())
# [end count]


# [region search]
def first_true(low: int, high: int, works) -> int:
    """Smallest x in low..high with works(x). works(high) must be true."""
    while low < high:
        middle = (low + high) // 2
        if works(middle):
            high = middle                # middle can be the answer
        else:
            low = middle + 1             # middle cannot be the answer
    return low
# [end search]


# [region stack]
def first_bracket_error(text: str) -> int | None:
    pairs = {")": "(", "]": "[", "}": "{"}
    open_at: list[int] = []              # positions of open brackets
    for i, char in enumerate(text):
        if char in "([{":
            open_at.append(i)
        elif char in pairs:
            if not open_at or text[open_at.pop()] != pairs[char]:
                return i
    return open_at[0] if open_at else None
# [end stack]


# [region bfs]
def distances(graph: dict[str, list[str]], start: str) -> dict[str, int]:
    steps = {start: 0}                   # also the list of seen nodes
    queue = deque([start])
    while queue:
        node = queue.popleft()           # DFS: use pop() and a set
        for neighbour in graph.get(node, []):
            if neighbour not in steps:   # mark it when you add it
                steps[neighbour] = steps[node] + 1
                queue.append(neighbour)
    return steps
# [end bfs]


# [region dijkstra]
def cheapest(graph: dict[str, list[tuple[str, int]]], start: str,
             goal: str) -> int | None:
    """Dijkstra. No price may be negative."""
    heap = [(0, start)]
    done: set[str] = set()
    while heap:
        price, node = heapq.heappop(heap)
        if node == goal:
            return price
        if node in done:
            continue                     # an old, more expensive entry
        done.add(node)
        for neighbour, extra in graph.get(node, []):
            if neighbour not in done:
                heapq.heappush(heap, (price + extra, neighbour))
    return None
# [end dijkstra]


# [region heap]
def k_largest(numbers, k: int) -> list[int]:
    heap: list[int] = []                 # the k best so far, worst on top
    for number in numbers:
        if len(heap) < k:
            heapq.heappush(heap, number)
        elif heap and number > heap[0]:
            heapq.heapreplace(heap, number)
    return sorted(heap, reverse=True)
# [end heap]


# [region prefix]
def range_sums(amounts: list[int], questions: list[tuple[int, int]]):
    before = [0, *accumulate(amounts)]   # before[i] = sum of amounts[:i]
    return [before[end] - before[start] for start, end in questions]
# [end prefix]


# [region areas]
def count_areas(grid: list[str]) -> int:
    """Count groups of '1' cells that touch by a side."""
    todo = {(r, c) for r, row in enumerate(grid)
            for c, cell in enumerate(row) if cell == "1"}
    areas = 0
    while todo:
        areas += 1
        stack = [todo.pop()]
        while stack:
            r, c = stack.pop()
            for cell in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)):
                if cell in todo:
                    todo.remove(cell)
                    stack.append(cell)
    return areas
# [end areas]
