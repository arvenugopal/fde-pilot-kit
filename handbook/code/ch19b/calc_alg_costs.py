"""Check the numbers of the table 'input size and acceptable cost'."""
import math
import random
import time
from collections import deque

from alg_packs import fewest_packs
from alg_templates import first_true


def seconds(job) -> float:
    start = time.perf_counter()
    job()
    return time.perf_counter() - start


def loop(steps: int) -> int:
    total = 0
    for i in range(steps):
        if i & 1:
            total += i
    return total


def main() -> None:
    print("steps: 2^20 =", 2 ** 20, "| 200^3 =", 200 ** 3,
          "| 3000^2 =", 3000 ** 2,
          "| 10^6 * log2 =", round(10 ** 6 * math.log2(10 ** 6)))
    print("halvings: 10^6 ->", math.ceil(math.log2(10 ** 6)),
          "| 10^9 ->", math.ceil(math.log2(10 ** 9)))
    speed = 10 ** 7 / min(seconds(lambda: loop(10 ** 7)) for _ in range(3))
    print(f"simple loop steps per second: {speed / 1e6:.0f} million")
    numbers = [random.random() for _ in range(10 ** 6)]
    print(f"sort 1 million floats: {seconds(lambda: sorted(numbers)):.2f} s")

    n = 200_000
    as_list, as_deque = list(range(n)), deque(range(n))

    def drain_list():
        while as_list:
            as_list.pop(0)

    def drain_deque():
        while as_deque:
            as_deque.popleft()
    print(f"empty a queue of {n}: list.pop(0) {seconds(drain_list):.2f} s, "
          f"deque.popleft() {seconds(drain_deque):.3f} s")
    names = [str(i) for i in range(20_000)]
    known = set(names)
    print("look up 20,000 names: list "
          f"{seconds(lambda: [x in names for x in names]):.2f} s, set "
          f"{seconds(lambda: [x in known for x in names]):.4f} s")
    asked = []
    first_true(1, 10 ** 12, lambda x: asked.append(x) or x > 10 ** 12 - 2)
    print("checks for an answer up to 10^12:", len(asked))
    print("11 & 10 =", 11 & 10, "| 2^31 bits hold 2 * 10^9:",
          (2 * 10 ** 9).bit_length())
    print("200,000 squared at 10 million steps per second:",
          f"{200_000 ** 2 / 10 ** 7 / 3600:.1f} hours")
    print("greedy packs for 30:", 1 + 5, "| best:",
          len(fewest_packs([1, 10, 25], 30)))
    totals = {"X": 10, "Y": 9 + 9, "Z": 10}
    print("top customer of both machines:", max(totals, key=totals.get))
    pairs = 1_000_000 * 999_999 // 2
    print(f"pairs of 1 million names: {pairs:.2e}")


if __name__ == "__main__":
    main()
