"""Checks every calculated number in the text of chapter 20."""
import math
import time
import tracemalloc
from datetime import date, timedelta
from decimal import Decimal

from messy_csv import parse_orders
from shrink import shrink
from test_tickets import big_log, too_many


def main() -> None:
    print("bisect steps for 64 and 1000 commits:",
          math.ceil(math.log2(64)), math.ceil(math.log2(1000)))

    calls = 0

    def counted(events):
        nonlocal calls
        calls += 1
        return too_many(events)
    print("shrink:", shrink(big_log(), counted), "calls:", calls)

    limits = [min(20, 0.5 * 2 ** n) for n in range(4)]
    print("backoff limits:", limits, "sum:", sum(limits),
          "average with full jitter:", sum(limits) / 2)
    print("three layers with 5 tries each:", 5 ** 3)

    print("queue of 1000 messages with 2 KB:", 1000 * 2 / 1000, "MB")
    print("in flight: 500 per second x 0.2 s =", 500 * 0.2)
    print("writes to find one bad message in 100:",
          1 + 2 * math.ceil(math.log2(100)))

    print("1,000 paths, 5 slots, 1 s each:", 1000 / 5, "s")
    print("crawler pages per second: 1 / 0.5 =", 1 / 0.5,
          ", 2 workers / 2 s =", 2 / 2)

    print("0.1 + 0.2 =", 0.1 + 0.2, "; round(2.675, 2) =", round(2.675, 2))
    print("three times 33.33 =", 3 * Decimal("33.33"))
    print("Excel day 46023 =", date(1899, 12, 30) + timedelta(days=46023))

    lines = ["order_id;date;customer;amount"]
    lines += [f'{n};01.02.2026;"Firma {n}";1.234,56' for n in range(100_000)]
    data = "\n".join(lines).encode()
    start = time.perf_counter()
    good = len(parse_orders(data).rows)
    print(f"{good} rows in {time.perf_counter() - start:.1f} s, "
          f"{len(data) / 1e6:.1f} MB")
    tracemalloc.start()
    result = parse_orders(data)
    peak = tracemalloc.get_traced_memory()[1]
    print(f"peak memory {peak / 1e6:.0f} MB, "
          f"{peak / len(data):.0f} times the file, {len(result.rows)} rows")


if __name__ == "__main__":
    main()
