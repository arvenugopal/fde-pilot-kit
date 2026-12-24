"""Case 1: emergency response. All inputs are invented."""
SEGMENTS = {"call": 2.4, "wait_free": 1.6, "leave": 1.4, "drive": 5.1}


def busy(jobs_hour: float, job_minutes: float) -> float:
    """Little's law: busy ambulances = arrivals x time per job."""
    return jobs_hour * job_minutes / 60


def results() -> dict[str, float]:
    total = sum(SEGMENTS.values())
    jobs_hour = 90_000 / (365 * 24)
    peak = jobs_hour * 1.8
    now, better = busy(peak, 65), busy(peak, 55)
    return {
        "mean_total": total,
        "share_before_wheels": (total - SEGMENTS["drive"]) / total,
        "jobs_hour": jobs_hour,
        "peak_hour": peak,
        "busy_now": now,
        "busy_better": better,
        "load_now": now / 24,
        "load_better": better / 24,
        "free_now": 24 - now,
        "free_better": 24 - better,
        "closer_unit_calls": 18_000 * 0.09,
        "km_in_2_min_at_40": 40 * 2 / 60,
    }


if __name__ == "__main__":
    for name, value in results().items():
        print(f"{name}: {value:,.3f}")
