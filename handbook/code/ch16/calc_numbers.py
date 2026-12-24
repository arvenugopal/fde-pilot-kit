"""Checks for all numbers and dates used in Chapter 16."""
from datetime import date, timedelta
from math import sqrt


def shares(right: int, unsure: int, wrong: int) -> dict[str, float]:
    total = right + unsure + wrong
    if total == 0:
        raise ValueError("no test questions")
    return {"right": right / total, "unsure": unsure / total,
            "wrong": wrong / total}


def wrong_per_day(questions: int, wrong_share: float) -> float:
    return questions * wrong_share


def wilson(hits: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% range for a share that was measured on n cases."""
    p = hits / n
    mid = p + z * z / (2 * n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    d = 1 + z * z / n
    return (mid - half) / d, (mid + half) / d


def weekday_shift(start: date, weeks: int) -> tuple[date, str]:
    end = start + timedelta(weeks=weeks)
    return end, end.strftime("%A")


def main() -> None:
    s = shares(184, 10, 6)
    print("policy assistant", {k: f"{v:.0%}" for k, v in s.items()})
    print("wrong per day at 1,000", wrong_per_day(1000, s["wrong"]))
    print("human errors", 9 / 300, "tool errors", round(4 / 300, 4),
          "not sure", round(40 / 300, 3))
    print("mistakes with people on the unsure cases",
          round(4 + 40 * 9 / 300, 1), "of 300")
    start = date(2027, 2, 1)
    print("old go-live", start.strftime("%A"), start)
    print("new go-live", *weekday_shift(start, 3))
    for d in (date(2027, 1, 11), date(2027, 1, 18), date(2027, 1, 29),
              date(2027, 2, 2), date(2027, 2, 8), date(2027, 2, 10),
              date(2027, 2, 12), date(2027, 3, 15), date(2027, 3, 22)):
        print("date check", d, d.strftime("%A"))
    print("status email", 291 / 300)
    print("active users", 9 / 40)
    print("scope creep days", 4 * 2, "of 20 =", 4 * 2 / 20)
    print("100 tokens in words", 100 * 0.75)
    low, high = wilson(6, 200)
    print("6 wrong of 200: per 1,000 between",
          round(1000 * low), "and", round(1000 * high))
    print("extra mistakes at 80% use, EUR", 0.8 * 25_500,
          "saved time", 0.8 * 286_875, "factor", 286_875 / 25_500)


if __name__ == "__main__":
    main()
