"""Case 8: telecom assistant. All inputs are invented."""
from calc_tools import show

WAIT_MS = {"caller has finished": 300, "last words to text": 120,
           "look up the bill": 250, "model, first sentence": 450,
           "first sound": 130, "phone network": 100}


def results() -> dict[str, float]:
    calls = 30_000
    hour = calls * 0.11
    normal = hour * 3.5 / 60
    in_scope = calls * 0.35
    solved = in_scope * 0.60
    return {
        "calls_busy_hour": hour, "open_calls": normal,
        "open_calls_outage": normal * 6,
        "in_scope": in_scope, "solved": solved,
        "solved_share_all": solved / calls,
        "hours_saved": solved * 7 / 60,
        "money_saved": solved * 7 / 60 * 30,
        "bot_cost_day": in_scope * 3.5 * 0.06,
        "bot_cost_day_all_calls": calls * 3.5 * 0.06,
        "wait_ms": sum(WAIT_MS.values()),
        "contained": 0.72, "really_solved": 0.72 - 0.12,
    }


if __name__ == "__main__":
    show(results())
