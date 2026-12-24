"""Every small example from the tools section, as a test."""
import asyncio
import bisect
import heapq
import itertools
import threading
import time
from collections import Counter, OrderedDict, defaultdict, deque
from contextlib import contextmanager
from dataclasses import dataclass, field, replace

import pytest


def test_dict():
    # [region dict]
    ages = {"lena": 30}
    assert ages.get("omar", 0) == 0            # no KeyError
    assert ages.pop("omar", None) is None      # remove if it is there
    assert list({"b": 1, "a": 2}) == ["b", "a"]     # keeps insert order
    # [end dict]


def test_ordered_dict():
    # [region ordered]
    order = OrderedDict(a=1, b=2, c=3)
    order.move_to_end("a")                     # now b, c, a
    assert order.popitem(last=False) == ("b", 2)     # the oldest
    assert next(iter(order)) == "c"            # look, do not remove
    # [end ordered]


def test_defaultdict_counter():
    # [region default]
    groups = defaultdict(list)
    for name in ["lena", "omar", "lara"]:
        groups[name[0]].append(name)           # no "if key in ..."
    assert groups["l"] == ["lena", "lara"]
    assert Counter("banana").most_common(1) == [("a", 3)]
    # [end default]


def test_deque():
    # [region deque]
    queue = deque([1, 2, 3])
    queue.append(4)
    assert queue.popleft() == 1                # O(1), list.pop(0) is O(n)
    last_two = deque([1, 2, 3], maxlen=2)      # keeps only the newest
    assert list(last_two) == [2, 3]
    # [end deque]


def test_heapq():
    # [region heap]
    heap = [(5, "low"), (1, "urgent")]
    heapq.heapify(heap)
    heapq.heappush(heap, (3, "normal"))
    assert heap[0] == (1, "urgent")            # look at the smallest
    assert heapq.heappop(heap) == (1, "urgent")
    # [end heap]


def test_bisect():
    # [region bisect]
    times = [10, 20, 20, 30]                   # must be sorted
    assert bisect.bisect_right(times, 20) == 3      # how many are <= 20
    assert bisect.bisect_left(times, 20) == 1       # how many are < 20
    bisect.insort(times, 25)                   # find is O(log n),
    assert times == [10, 20, 20, 25, 30]       # but the insert is O(n)
    # [end bisect]


def test_dataclass():
    # [region dataclass]
    @dataclass(order=True)
    class Job:
        priority: int
        name: str = field(compare=False)
    assert min(Job(2, "b"), Job(1, "z")).name == "z"
    assert replace(Job(2, "b"), priority=9).priority == 9     # a copy
    # [end dataclass]


def test_itertools():
    # [region itertools]
    assert list(itertools.pairwise([1, 4, 9])) == [(1, 4), (4, 9)]
    runs = [(k, len(list(g))) for k, g in itertools.groupby("aabaa")]
    assert runs == [("a", 2), ("b", 1), ("a", 2)]    # neighbours only
    assert list(itertools.islice(itertools.count(5), 3)) == [5, 6, 7]
    # [end itertools]


def test_generator():
    # [region generator]
    def in_batches(items, size):
        items = iter(items)
        while batch := list(itertools.islice(items, size)):
            yield batch                        # stops here until next()
    assert list(in_batches(range(5), 2)) == [[0, 1], [2, 3], [4]]
    # [end generator]


def test_contextmanager():
    # [region context]
    @contextmanager
    def timer(result):
        start = time.perf_counter()
        try:
            yield                              # the "with" body runs here
        finally:                               # also after an exception
            result.append(time.perf_counter() - start)
    # [end context]

    seconds = []
    with timer(seconds):
        sum(range(1000))
    assert seconds[0] > 0
    with pytest.raises(KeyError):
        with timer(seconds):
            raise KeyError
    assert len(seconds) == 2


def test_lock():
    # [region lock]
    lock, stock, sold = threading.Lock(), [1], []

    def buy():
        with lock:                             # check and change together
            if stock[0] > 0:
                stock[0] -= 1
                sold.append(1)
    # [end lock]

    threads = [threading.Thread(target=buy) for _ in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert sold == [1] and stock == [0]


def test_asyncio():
    # [region asyncio]
    async def fetch(name, limit):
        async with limit:                      # at most 2 at a time
            await asyncio.sleep(0.01)          # stands for a network call
            return name.upper()
    async def main():
        limit = asyncio.Semaphore(2)
        jobs = [fetch(n, limit) for n in ("a", "b", "c")]
        return await asyncio.gather(*jobs)     # results keep the order
    assert asyncio.run(main()) == ["A", "B", "C"]
    # [end asyncio]
