"""Case 6: job queue. All inputs are invented."""
from calc_tools import in_progress, per_second, show

JOBS, SECONDS, WORKERS = 2_000_000, 40, 2_000
SHARE = {"urgent": 0.10, "normal": 0.60, "bulk": 0.30}


def longest_waits(step_hours: float, tick: int = 10) -> dict[str, float]:
    """Hours. Two peak hours, then normal load. Jobs flow like water.

    A job's place in the line is: creation time + step x priority.
    """
    peak, capacity = per_second(JOBS, 4), WORKERS / SECONDS
    rest = (JOBS - peak * 7_200) / (22 * 3_600)
    line = {name: [] for name in SHARE}      # [created, jobs left]
    first = dict.fromkeys(SHARE, 0)
    worst = dict.fromkeys(SHARE, 0.0)
    offset = {name: i * step_hours * 3_600 for i, name in enumerate(SHARE)}
    for now in range(0, 8 * 3_600, tick):
        rate = peak if now < 7_200 else rest
        for name, share in SHARE.items():
            line[name].append([now, rate * share * tick])
        room = capacity * tick
        while room > 1e-9:
            heads = [(line[n][first[n]][0] + offset[n], n) for n in SHARE
                     if first[n] < len(line[n])]
            if not heads:
                break
            name = min(heads)[1]
            head = line[name][first[name]]
            used = min(room, head[1])
            head[1] -= used
            room -= used
            worst[name] = max(worst[name], (now - head[0]) / 3_600)
            if head[1] <= 1e-9:
                first[name] += 1
    return worst


def results() -> dict[str, float]:
    avg, peak = per_second(JOBS), per_second(JOBS, 4)
    capacity = WORKERS / SECONDS
    backlog = (peak - capacity) * 2 * 3_600
    rest = (JOBS - peak * 7_200) / (22 * 3_600)
    out = {
        "avg_per_s": avg, "peak_per_s": peak,
        "workers_avg": in_progress(avg, SECONDS),
        "workers_peak": in_progress(peak, SECONDS),
        "capacity_per_s": capacity, "backlog": backlog,
        "longest_wait_no_priorities_h": backlog / capacity / 3_600,
        "arrivals_after_peak": rest,
        "drain_h": backlog / (capacity - rest) / 3_600,
        "rows_gb_30_days": JOBS * 1_000 * 30 / 1e9,
        "db_writes_per_s_peak": peak + 2 * capacity + WORKERS / 20,
    }
    for step in (0, 1 / 6, 2, 1_000):
        for name, hours in longest_waits(step).items():
            out[f"wait_{name}_step_{step:.2f}h"] = hours
    return out


if __name__ == "__main__":
    show(results())
