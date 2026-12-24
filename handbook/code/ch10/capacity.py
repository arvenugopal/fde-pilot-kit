"""Little's law, token limits and queue time."""
from agent_cost import RUNS_PER_DAY, AgentRun
from latency import run_seconds


# [region capacity]
def in_progress(per_second: float, seconds: float) -> float:
    """Little's law: arrivals per second x time in the system."""
    return per_second * seconds


def job_minutes(items: int, tokens_in: int, tokens_out: int,
                rpm: int, itpm: int, otpm: int) -> dict[str, float]:
    """Time for a large job under each limit. The largest one counts."""
    return {"requests": items / rpm,
            "input tokens": items * tokens_in / itpm,
            "output tokens": items * tokens_out / otpm}


def wait_factor(load: float) -> float:
    """Average wait in units of service time (one server, M/M/1)."""
    if not 0 <= load < 1:
        raise ValueError("load must be from 0 to below 1")
    return load / (1 - load)
# [end capacity]


def main() -> None:
    average = RUNS_PER_DAY / 86_400
    peak = 3 * average
    print(f"average {average:.2f} runs/s, peak {peak:.2f} runs/s")
    seconds = run_seconds(5, 0.8, 400, 80, 0.5)
    print(f"runs in progress at peak: {in_progress(peak, seconds):.0f}")
    run = AgentRun()
    minute = peak * 60
    print(f"peak per minute: input {minute * run.total_input() / 1e6:.1f}M,"
          f" new input {minute * run.new_input() / 1e6:.2f}M,"
          f" output {minute * run.total_output() / 1e3:.0f}K")
    job = job_minutes(2_000_000, 1_500, 200,
                      rpm=13_000, itpm=10_000_000, otpm=2_000_000)
    for limit, minutes in job.items():
        print(f"job limited by {limit:<14}{minutes:6.0f} minutes")
    cached = job_minutes(2_000_000, 500, 200,
                         rpm=13_000, itpm=10_000_000, otpm=2_000_000)
    print(f"with 1,000 cached tokens each: {max(cached.values()):.0f}"
          " minutes")
    rate = 2_000_000 / (max(job.values()) * 60)
    print(f"{rate:.0f} requests/s x 4 s ="
          f" {in_progress(rate, 4):.0f} in progress")
    for load in (0.5, 0.8, 0.9, 0.95):
        print(f"load {load:.0%}: wait = {wait_factor(load):.0f} x"
              " service time")


if __name__ == "__main__":
    main()
