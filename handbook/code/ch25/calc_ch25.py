"""Every number in Chapter 25 that was calculated. Run it to check them."""
from __future__ import annotations

import json

from council.prompts import READ, WORK
from council.schema import DocRead, flat_schema
from council.tools import SPECS

# 1. Time plans (minutes, and hours for the week)
THREE_HOURS = [20, 15, 45, 40, 25, 15, 20]
FIVE_HOURS = [25, 25, 60, 70, 40, 30, 25, 25]
WEEK = [2, 1, 2, 2.5, 1.5, 1.5, 1, 0.5]


def upper_bound(cases: int, level: float = 0.95) -> float:
    """Zero mistakes in n cases: how high can the true rate still be?"""
    return 1 - (1 - level) ** (1 / cases)


# 2. Cost of one case (assumed tokens, prices in dollars per million)
READ_IN, READ_OUT = 30_000, 3_000       # five documents, 30 pages
DRAFT_IN, DRAFT_OUT = 4 * 8_000, 3_000  # four steps, the history repeats


def cost(tokens_in: int, tokens_out: int, price_in: float,
         price_out: float) -> float:
    return (tokens_in * price_in + tokens_out * price_out) / 1_000_000


def main() -> None:
    print("three hours:", sum(THREE_HOURS), "min")
    print("five hours:", sum(FIVE_HOURS), "min")
    print("week:", sum(WEEK), "hours")
    for n in (18, 50, 100, 300):
        print(f"0 mistakes in {n}: true rate up to {upper_bound(n):.1%}")
    per_case = cost(READ_IN + DRAFT_IN, READ_OUT + DRAFT_OUT, 2, 10)
    print(f"tokens per case: {READ_IN + DRAFT_IN:,} in, "
          f"{READ_OUT + DRAFT_OUT:,} out")
    print(f"cost per case: {per_case:.3f} dollars")
    print(f"1,200 cases a year: {1200 * per_case:,.0f} dollars")
    print(f"120,000 cases a year: {120_000 * per_case:,.0f} dollars, "
          f"{120_000 / 250:.0f} per working day")
    batch = cost(READ_IN, READ_OUT, 1, 5) + cost(DRAFT_IN, DRAFT_OUT, 2, 10)
    print(f"with batch price for reading: {120_000 * batch:,.0f} dollars")
    print("time, 5 documents and 4 steps at 8 s:",
          (5 + 4) * 8, "s one by one,", (1 + 4) * 8, "s in parallel")
    items, dims = 50_000, 1536
    print(f"vectors: {items * dims * 4 / 1e6:.0f} MB for {items:,}, "
          f"{100 * items * dims * 4 / 1e9:.1f} GB for {100 * items:,}")
    print(f"embedding {items:,} products of 200 tokens: "
          f"{items * 200 / 1e6 * 0.02:.2f} dollars")
    print("fixed text of the reading step, about",
          len(READ + json.dumps(flat_schema(DocRead))) // 4, "tokens")
    tools = "".join(s.name + s.description + json.dumps(flat_schema(s.args))
                    for s in SPECS)
    print("fixed text of the drafting step, about",
          len(WORK + tools) // 4, "tokens")


if __name__ == "__main__":
    main()
