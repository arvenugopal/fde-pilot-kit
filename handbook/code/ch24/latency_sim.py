"""Case 9: sum of stages, slow requests and caches. Invented times."""
import math
import random

# stage: (typical ms, ms that 95 of 100 requests stay below)
TODAY = [("network and app", 80, 130), ("embed the question", 100, 240),
         ("vector search", 70, 140), ("rights check", 50, 110),
         ("rerank", 230, 380), ("write the answer", 850, 1_400)]
NEW = [("network and app", 28, 45), ("login and rights", 4, 9),
       ("embed the question", 9, 14)]
NEW_PARALLEL = [("vector search", 14, 26), ("keyword search", 12, 24)]
RERANK_20, RERANK_10 = ("rerank 20", 23, 34), ("rerank 10", 13, 20)


def draw(rng: random.Random, typical: float, p95: float) -> float:
    sigma = math.log(p95 / typical) / 1.645
    return typical * math.exp(rng.gauss(0, sigma))


def percentile(values: list[float], share: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(share * len(ordered)))]


def run(count: int = 50_000, seed: int = 24) -> dict[str, float]:
    rng = random.Random(seed)
    today = [sum(draw(rng, t, p) for _, t, p in TODAY)
             for _ in range(count)]
    search = [sum(draw(rng, t, p) for _, t, p in TODAY[:-1])
              for _ in range(count)]
    new = {name: [sum(draw(rng, t, p) for _, t, p in NEW + [last])
                  + max(draw(rng, t, p) for _, t, p in NEW_PARALLEL)
                  for _ in range(count)]
           for name, last in (("20", RERANK_20), ("10", RERANK_10))}
    cached = [5.0 if rng.random() < 0.4 else value for value in search]
    result = {}
    for name, values in (("today, with answer", today),
                         ("today, search only", search),
                         ("search with 40% cache hits", cached),
                         ("new path, rerank 20", new["20"]),
                         ("new path, rerank 10", new["10"])):
        result[name + "|p50"] = percentile(values, 0.50)
        result[name + "|p95"] = percentile(values, 0.95)
        result[name + "|mean"] = sum(values) / count
    result["sum of p95, today"] = sum(p for _, _, p in TODAY)
    return result


def report() -> str:
    data = run()
    rows = ["path                          mean    p50    p95   (ms)"]
    for name in ("today, with answer", "today, search only",
                 "search with 40% cache hits", "new path, rerank 20",
                 "new path, rerank 10"):
        rows.append(f"{name:<27}{data[name + '|mean']:>7,.0f}"
                    f"{data[name + '|p50']:>7,.0f}"
                    f"{data[name + '|p95']:>7,.0f}")
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    print(report(), end="")
