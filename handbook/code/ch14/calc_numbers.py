"""Checks the numbers in the text of chapter 14."""
import math
import random

print("--- SLO and error budget")
requests, days = 1_200_000, 28
for name, target in (("answered", 0.995), ("fast", 0.95)):
    print(name, "budget:", round(requests * (1 - target)))
per_minute = requests / (days * 24 * 60)
outage = per_minute * 45
print("requests per minute:", round(per_minute, 1))
print("45 minutes down:", round(outage), "failed =",
      f"{outage / 6000:.0%} of the budget")
print("error rate 2% burns", 0.02 / 0.005, "times too fast; budget lasts",
      days / (0.02 / 0.005), "days")
graded = 400 * 4
print("graded answers:", graded, "allowed bad at 95%:", round(graded * 0.05))
margin = 1.96 * math.sqrt(0.95 * 0.05 / 400)
print("one week, 400 answers, 95% good: +/-", round(100 * margin, 1),
      "points")

print("--- retries")
print("10% failures, up to 3 attempts:", round(1 + 0.1 + 0.01, 2),
      "calls per request")
print("three layers with 3 attempts each:", 3 ** 3)

print("--- silent failure")
print("0.8% of 40,000 answers a day:", round(0.008 * 40_000))

print("--- p95 of parts and p95 of the whole")
rng = random.Random(7)


def p95(values: list[float]) -> float:
    return sorted(values)[int(0.95 * len(values))]


parts = [[rng.lognormvariate(math.log(m), 0.8) for _ in range(100_000)]
         for m in (0.3, 0.8, 1.5, 4.0)]
whole = [sum(row) for row in zip(*parts)]
print("sum of the p95 of four parts:", round(sum(map(p95, parts)), 1),
      "s; p95 of the whole:", round(p95(whole), 1), "s")

print("--- latency case")
before = {"login and gateway": 0.1, "waiting in queue": 2.4,
          "query rewrite (model)": 1.3, "search": 0.4, "rerank": 0.5,
          "first token": 2.6, "900 tokens at 60/s": 900 / 60,
          "safety check (model)": 1.9}
after = {"login and gateway": 0.1, "waiting in queue": 0.2,
         "query rewrite (model)": 0.0, "search": 0.4, "rerank": 0.5,
         "first token": 1.1, "350 tokens at 60/s": 350 / 60,
         "safety check (model)": 0.0}
for label, table in (("before", before), ("after", after)):
    print(label, "total", round(sum(table.values()), 1), "s")
print("writing is", f"{15 / sum(before.values()):.0%}", "of the time before")
print("first text before:", round(sum(before.values()), 1),
      "after:", round(0.1 + 0.2 + 0.4 + 0.5 + 1.1, 1),
      "with one sentence of 20 tokens and a check of 0.3 s:",
      round(2.3 + 20 / 60 + 0.3, 1))

print("--- traffic times ten")
old_rps, seconds = 5, 12
print("calls at the same time: before", old_rps * seconds, "after",
      old_rps * 10 * seconds)
quota = 2_000_000
need = 50 * 60 * 3000
print("input tokens per minute needed:", need, "quota", quota,
      "=> served:", round(quota / 60 / 3000, 1), "requests per second")
rate = 50 * 0.9
large = rate * 0.4
print("after moving 10% batch work away:", rate, "large model:", large,
      "requests/s =>", round(large * 60 * 1800), "tokens per minute")
steps = math.ceil(math.log(10) / math.log(1.5))
print("ten times with +50% every 15 minutes:", steps, "steps =",
      steps * 15, "minutes")
print("queue: 50 in, 11 out, after 60 s waiting:", (50 - 11) * 60,
      "wait for the last one:", round((50 - 11) * 60 / 11), "s")

print("--- A/B test size")
p1, p2 = 0.90, 0.85
size = (1.96 + 0.8416) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p1 - p2) ** 2
print("90% against 85%:", math.ceil(size), "graded answers per version")
p2 = 0.88
size = (1.96 + 0.8416) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p1 - p2) ** 2
print("90% against 88%:", math.ceil(size), "graded answers per version")
seen = 0.05 * 20_000 * 0.02
print("canary 5% of 20,000 requests a day, 2% graded:", seen, "a day")

print("days to reach 683 graded canary answers:", math.ceil(683 / seen))

print("--- third-party API case")
print("failed calls:", f"{412 / 52_000:.2%}", "at the full hour:",
      f"{380 / 412:.0%}")

print("--- cost")
model_calls, dollars = 8_000 * 30, 0.0052 + 0.0094
print("one agent run:", round(dollars, 4), "month at 8,000 runs a day:",
      round(model_calls * dollars))
