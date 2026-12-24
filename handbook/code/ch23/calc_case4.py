"""Case 4: late shipments. All inputs are invented."""
from stats_tools import group_size

CAUSES = {"papers": 0.31, "cutoff": 0.27, "carrier": 0.22,
          "weather": 0.12, "address": 0.08}


def effective_size(customers: int, per_customer: float,
                   rho: float) -> float:
    """Independent shipments that a group split by customer is worth.

    rho = how similar the shipments of one customer are (0 to 1).
    """
    m = per_customer
    return customers * m / (1 + (m - 1) * rho)


def results() -> dict[str, float]:
    shipments, late = 40_000, 7_200
    cross, cross_late = 16_000, 4_480
    papers = late * CAUSES["papers"]
    avoided = papers * 0.6 * 0.7
    new_cross = (cross_late - avoided) / cross
    return {
        "cause_sum": sum(CAUSES.values()),
        "late_rate": late / shipments,
        "papers": papers, "avoided": avoided,
        "late_rate_new": (late - avoided) / shipments,
        "money": avoided * 40,
        "cross_rate": cross_late / cross, "cross_rate_new": new_cross,
        "group": group_size(cross_late / cross, round(new_cross, 3)),
        "cross_per_week": cross / 30 * 7,
        "worth_1_week": effective_size(50, cross / 30 * 7 / 100, 0.1),
        "worth_4_weeks": effective_size(50, cross / 30 * 28 / 100, 0.1),
        "worth_12_weeks": effective_size(50, cross / 30 * 84 / 100, 0.1),
    }


if __name__ == "__main__":
    for name, value in results().items():
        print(f"{name}: {value:,.4f}")
