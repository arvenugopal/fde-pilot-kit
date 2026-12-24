"""Case 2: three fraud systems. All inputs are invented."""
from stats_tools import wilson


def results() -> dict[str, float]:
    rate_a = 1_000 / 4_000_000
    rate_b = 900 / 1_500_000
    rate_c_label = 4_000 / 500_000
    true_share = 12 / 200
    low, high = wilson(12, 200)
    alerts = 20_000 + 6_000 + 4_000
    hours = alerts * 8 / 60
    return {
        "rate_a": rate_a, "rate_b": rate_b, "rate_c_label": rate_c_label,
        "c_vs_a": rate_c_label / rate_a,
        "true_share": true_share, "low": low, "high": high,
        "c_true": 4_000 * true_share,
        "rate_c_true": 4_000 * true_share / 500_000,
        "alerts": alerts, "hours": hours, "people": hours / 130,
    }


if __name__ == "__main__":
    for name, value in results().items():
        print(f"{name}: {value:,.5f}")
