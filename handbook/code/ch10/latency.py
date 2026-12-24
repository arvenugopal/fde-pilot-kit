"""Latency budgets for a search, and what a cache does to p95."""
import random
from math import ceil

TODAY = {"network and login": 40, "query embedding, external API": 90,
         "vector search": 50, "reranking, external API": 120,
         "LLM: first token": 700, "LLM: 25 more tokens": 500}
TARGET = {"network and login, same region": 20, "cache lookup": 5,
          "query embedding, small local model": 15,
          "keyword and vector search": 25, "small local reranker": 20,
          "user rights and page data": 10}


# [region percentile]
def percentile(values: list[float], share: float) -> float:
    """Smallest value that covers this share of all requests."""
    if not values or not 0 < share <= 1:
        raise ValueError("need values and a share from 0 to 1")
    # round() removes tiny errors: 0.07 * 100 is 7.000000000000001
    rank = ceil(round(share * len(values), 9))
    return sorted(values)[rank - 1]


def with_cache(hit_percent: int, hit_ms: float,
               miss_ms: float) -> tuple[float, float]:
    """Average and p95 for 100 requests with a cache."""
    times = [hit_ms] * hit_percent + [miss_ms] * (100 - hit_percent)
    return sum(times) / len(times), percentile(times, 0.95)
# [end percentile]


# [region run]
def run_seconds(calls: int, first_token: float, output_tokens: int,
                tokens_per_second: float, tool: float) -> float:
    """Calls one after the other, with one tool call between them."""
    writing = output_tokens / tokens_per_second
    return calls * (first_token + writing) + (calls - 1) * tool
# [end run]


def sum_of_p95(steps: int = 5, runs: int = 20_000) -> tuple[float, float]:
    """Compare the sum of p95 values with the p95 of the sum."""
    rng = random.Random(7)
    table = [[rng.lognormvariate(3, 0.6) for _ in range(steps)]
             for _ in range(runs)]
    per_step = sum(percentile([row[i] for row in table], 0.95)
                   for i in range(steps))
    return per_step, percentile([sum(row) for row in table], 0.95)


def main() -> None:
    print("today:", sum(TODAY.values()), "ms")
    print("target:", sum(TARGET.values()), "ms")
    for hits in (0, 60, 90, 94, 95, 96):
        mean, p95 = with_cache(hits, 20, 1_500)
        print(f"cache hits {hits:>2}%: average {mean:7.0f} ms,"
              f" p95 {p95:6.0f} ms")
    print("tokens in 100 ms at 200 tokens per second:", 200 * 0.1)
    print(f"agent run: {run_seconds(5, 0.8, 400, 80, 0.5):.0f} s,"
          f" writing {5 * 400 / 80:.0f} s")
    a, b = sum_of_p95()
    print(f"sum of p95 {a:.0f}, p95 of the sum {b:.0f},"
          f" ratio {b / a:.2f}")


if __name__ == "__main__":
    main()
