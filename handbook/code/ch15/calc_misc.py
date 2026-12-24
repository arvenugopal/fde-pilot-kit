"""Checks for all other numbers in Chapter 15."""
from datetime import date, timedelta
from math import comb, sqrt

# Workflow map: minutes of work and of waiting for one message.
WORK_MIN = {"open and read": 1.5, "find shipment": 1.0, "type new time": 1.5}
WAIT_MIN = {"wait in the shared inbox": 95}

# Use case scoring: five criteria, 1 (bad) to 5 (good), with weights.
WEIGHTS = {"value": 3, "feasible": 2, "data": 2, "risk": 2, "owner": 1}
SCORES = {
    "read carrier messages": dict(value=4, feasible=4, data=4, risk=4,
                                  owner=5),
    "customer chatbot": dict(value=3, feasible=4, data=2, risk=2, owner=2),
    "predict delays": dict(value=5, feasible=2, data=1, risk=3, owner=2),
}

# Estimate: best, likely, worst case in working days.
TASKS = {
    "Access and data connection": (3, 8, 25),
    "Extraction and rules": (5, 8, 15),
    "Test set and evaluation": (3, 5, 8),
    "Review screen": (4, 6, 10),
    "Write back to the TMS": (4, 10, 30),
}


def total_score(scores: dict[str, int]) -> int:
    return sum(WEIGHTS[k] * v for k, v in scores.items())


def three_point(best: float, likely: float, worst: float) -> float:
    return (best + 4 * likely + worst) / 6


def wilson(right: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = right / n
    mid = p + z * z / (2 * n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    d = 1 + z * z / n
    return (mid - half) / d, (mid + half) / d


def at_most(k: int, n: int, p: float) -> float:
    """Chance of k or fewer hits in n tries (binomial)."""
    return sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k + 1))


def at_least(k: int, n: int, p: float) -> float:
    return 1 - at_most(k - 1, n, p)


def plan_checks() -> None:
    """Goal, night shift, acceptance test, pilot and calendar."""
    print("night messages", 600 * 0.10, "staffed hours 5 to 22:", 17)
    per_hour = 600 * 0.90 / 17
    minutes = 4 - 0.80 * 2.55
    print("staffed: per hour", round(per_hour, 1), "minutes each",
          round(minutes, 2), "work hours per hour",
          round(per_hour * minutes / 60, 2))
    print("night backlog hours", round(60 * minutes / 60, 1))
    print("drafts in 470 messages", round(470 * 0.85))
    for p in (0.94, 0.97):
        print(f"true {p:.0%}: pass at 384 of 400 "
              f"{at_least(384, 400, p):.2f}, at 388 of 400 "
              f"{at_least(388, 400, p):.2f}")
    print("not sure, true 15%: at most 84 of 470",
          round(at_most(84, 470, 0.15), 2))
    print("used drafts in pilot at 70%", 2400 * 0.85 * 0.70)
    print("800 checks: wrong at 1%", 8, "at 3%", 24)
    for p in (0.01, 0.03):
        print(f"true {p:.0%}: at most 12 of 800 "
              f"{at_most(12, 800, p):.3f}")
    print("wrong after check if 96% of drafts are right",
          round(0.04 / 3, 4))
    effort = 42.5 * 1.3
    print("effort with 30% extra", effort, "plus 30 pilot days",
          effort + 30, "EUR", (effort + 30) * 1400)
    start = date(2027, 1, 11)
    for weeks in (9, 15, 20):
        day = start + timedelta(weeks=weeks)
        print("after", weeks, "weeks", day, day.strftime("%A"))


def main() -> None:
    print("work minutes", sum(WORK_MIN.values()))
    print("work hours per day, 600 messages",
          600 * sum(WORK_MIN.values()) / 60)
    print("wait hours", round(95 / 60, 2))
    total = sum(WORK_MIN.values()) + sum(WAIT_MIN.values())
    print("share of waiting", round(95 / total, 3))
    print("late per day", 2500 * 0.08)
    print("late with unread message", 2500 * 0.08 * 0.38)
    print("max score", 5 * sum(WEIGHTS.values()))
    for name, s in SCORES.items():
        print(name, total_score(s))
    exp = {k: three_point(*v) for k, v in TASKS.items()}
    for k, v in exp.items():
        print(k, round(v, 1))
    print("sum best", sum(v[0] for v in TASKS.values()))
    print("sum likely", sum(v[1] for v in TASKS.values()))
    print("sum expected", round(sum(exp.values()), 1))
    print("sum worst", sum(v[2] for v in TASKS.values()))
    print("naive saving EUR", 600 * 4 / 60 * 250 * 45)
    new = 600 * (0.85 * 1 + 0.15 * 4) / 60
    print("hours before, after, saved", 40, new, 40 - new)
    print("saved hours at 80% use", 0.8 * (40 - new),
          "jobs of 8h", 0.8 * (40 - new) / 8)
    print("extra errors per day, everybody uses it", 600 * 0.85 * 0.005)
    print("rescued shipments upside", 200 * 0.38 * 0.10 * 250,
          200 * 0.38 * 0.10 * 250 * 30)
    late_access = 25 + 30 + exp["Extraction and rules"]
    late_access += exp["Test set and evaluation"] + exp["Review screen"]
    print("weeks expected", 42.5 / 5, "weeks with both late",
          round(late_access / 5, 1))
    print("pilot messages", 600 * 8 / 40 * 20)
    plan_checks()
    print("model calls per year", 600 * 250 * 0.02, "EUR")
    print("customer time", 60 * 500, "EUR")
    from dataclasses import replace

    from calc_roi import Case, yearly_net
    print("net with 3 min review",
          round(yearly_net(replace(Case(), review_min=3.0))))
    print("exercise 3: saved minutes", 300 * 5 - (240 * 1 + 60 * 5))
    for right, n in ((388, 400), (97, 100)):
        lo, hi = wilson(right, n)
        print(f"{right}/{n} = {right / n:.1%}, 95% range "
              f"{lo:.1%} to {hi:.1%}")


if __name__ == "__main__":
    main()
