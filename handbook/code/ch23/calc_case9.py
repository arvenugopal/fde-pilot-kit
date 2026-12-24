"""Case 9: late quality signals. All inputs are invented."""
import random
from statistics import NormalDist, mean


def false_alarms_day(signals: int, points_hour: float) -> float:
    """3-sigma alarms per 16-hour day when nothing is wrong."""
    outside = 2 * (1 - NormalDist().cdf(3))
    return signals * points_hour * 16 * outside


def mean_points_to_run(length: int) -> int:
    """Average points until `length` in a row on one side (fair coin)."""
    return 2 ** length - 1


def hours_to_alarm(sigma_per_hour: float, runs: int = 4_000,
                   seed: int = 1) -> tuple[float, float]:
    """Rule 1 on one signal, one point per 30 minutes, steady drift.

    Returns (mean hours to the alarm, share found within one hour).
    """
    rng = random.Random(seed)
    hours = []
    for _ in range(runs):
        i = 1
        while abs(rng.gauss(0, 1) + sigma_per_hour * i / 2) <= 3:
            i += 1
        hours.append(i / 2)
    return mean(hours), sum(h <= 1 for h in hours) / runs


def results() -> dict[str, float]:
    per_hour = 6_000 / 16
    bad_now = 4 * per_hour * 0.20
    bad_new = 1.0 * per_hour * 0.20
    saved = 6 * (bad_now - bad_new)
    scrap_month = 6_000 * 0.024 * 21
    many = false_alarms_day(12, 12)
    few = false_alarms_day(3, 2)
    slow_mean, slow_hit = hours_to_alarm(1)
    fast_mean, fast_hit = hours_to_alarm(3)
    return {
        "bad_2_hours": 2 * per_hour * 0.20,
        "saved_2_hours": 6 * (bad_now - 2 * per_hour * 0.20),
        "money_2_hours": 6 * (bad_now - 2 * per_hour * 0.20) * 18,
        "drift1_mean_h": slow_mean, "drift1_in_1h": slow_hit,
        "drift3_mean_h": fast_mean, "drift3_in_1h": fast_hit,
        "few_per_week_5_days": 5 * few,
        "test_drifts": 6 * 4,
        "per_hour": per_hour, "lag_hours": 1_500 / per_hour,
        "bad_now": bad_now, "bad_new": bad_new,
        "bad_month": 6 * bad_now, "saved_month": saved,
        "money_month": saved * 18,
        "scrap_month": scrap_month, "drift_share": 6 * bad_now / scrap_month,
        "many_day": many, "few_day": few, "few_days_between": 1 / few,
        "events_year": 6 * 12,
        "run8_points": mean_points_to_run(8),
        "run8_days": mean_points_to_run(8) / (3 * 2 * 16),
    }


if __name__ == "__main__":
    for name, value in results().items():
        print(f"{name}: {value:,.4f}")
