"""Case 7: playground. All inputs are invented."""
from calc_tools import cost, in_progress, per_second, show


def results() -> dict[str, float]:
    runs = 30_000 * 40
    peak = per_second(runs, 4)
    return {
        "runs_m": runs / 1e6, "avg_per_s": per_second(runs),
        "peak_per_s": peak, "open_streams": in_progress(peak, 12),
        "gb_day": runs * 8_000 / 1e9,
        "tb_90_days": runs * 8_000 * 90 / 1e12,
        "cost_day_middle": runs * cost(1_200, 400, 2, 10),
        "cost_run": cost(1_200, 400, 2, 10),
        "chunks_per_s_peak": in_progress(peak, 12) * 20,
        "redraws_3_panes": 3 * 60,
    }


if __name__ == "__main__":
    show(results())
