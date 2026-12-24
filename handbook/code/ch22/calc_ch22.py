"""Checks every number that chapter 22 states in the text."""
import re
from pathlib import Path

here = Path(__file__).parent


def grab(file: str, pattern: str) -> float:
    return float(re.search(pattern, (here / file).read_text()).group(1))


times = [grab(f"out_p16_{n}.txt", r"Execution Time: ([\d.]+) ms")
         for n in ("1_before", "2_index_only", "3_index_and_range")]
print("ms:", times, "speed-up:", round(times[0] / times[1], 1),
      round(times[0] / times[2]))
pages = [grab("out_p16_1_before.txt", r"shared hit=(\d+)"),
         grab("out_p16_3_index_and_range.txt", r"shared hit=(\d+)")]
print("pages:", pages, "MB:", pages[0] * 8192 / 1e6)
guess = grab("out_p16_1_before.txt", r"rows=(\d+)")
print("planner guess before:", guess, "real rows: 139")

place = 1 + 0.95 * 99                    # percentile_cont, 100 rows
print("place:", place, "p95:", 195 + (place - 95) * (2000 - 195))
assert abs(195 + (place - 95) * (2000 - 195) - 285.25) < 1e-6
assert (285.25 + 3804.50) / 2 == 2044.875

print("days to limit:", round((90 - 76.8) / 0.58, 1))
assert round((90 - 76.8) / 0.58) == 23
assert round(100 * 3 / 8, 1) == 37.5     # customer 4, naive join
assert round(100 * 1 / 6, 1) == 16.7     # customer 4, real rate

# Two servers with 100 requests each: always 10 ms, always 1,000 ms
both = sorted([10] * 100 + [1000] * 100)
print("average of p95:", (10 + 1000) / 2, "true p95:", both[189])
assert (10 + 1000) / 2 == 505 and both[189] == both[190] == 1000
assert 6 + 2 == 8                        # hours without a usable value
