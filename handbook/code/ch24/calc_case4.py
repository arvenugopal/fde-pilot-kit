"""Case 4: re-routing late shipments. All inputs are invented."""
from calc_tools import cost, show


def results() -> dict[str, float]:
    active, decisions = 60_000, 1_000
    accepted = decisions * 0.45
    on_time = accepted * 0.70
    saved, extra = on_time * 85, accepted * 30
    day = cost(decisions * 8 * 6_000, decisions * 8 * 400, 4, 20)
    return {
        "risk_events": active * 0.05,
        "per_manager": decisions / 500,
        "accepted": accepted, "on_time": on_time,
        "penalty_avoided": saved, "extra_freight": extra,
        "net_day": saved - extra,
        "break_even_success": 30 / 85,
        "model_cost_day": day, "model_cost_decision": day / decisions,
        "storm_seats_short": 2_000 * 0.45 - 600,
    }


if __name__ == "__main__":
    show(results())
