"""Cost of an agent that runs 100,000 times per day."""
from dataclasses import dataclass

from prices import PRICES, Price, dollars


# [region shape]
@dataclass(frozen=True)
class AgentRun:
    """The tokens of one run. All numbers are assumptions."""
    calls: int = 5              # model calls in one run
    shared: int = 8_000         # system prompt and tools, same for all
    task: int = 1_000           # the user's task
    tool_result: int = 800      # added after each call
    output: int = 400           # per call, with thinking

    def __post_init__(self) -> None:
        if self.calls < 1:
            raise ValueError("a run needs at least one call")

    def total_input(self) -> int:
        """Every call sends the whole history again."""
        grow = self.tool_result + self.output
        return sum(self.shared + self.task + grow * i
                   for i in range(self.calls))

    def new_input(self) -> int:
        """Input that no earlier call has seen: task and new turns."""
        grow = self.tool_result + self.output
        return self.task + grow * (self.calls - 1)

    def total_output(self) -> int:
        return self.output * self.calls


def cost_plain(run: AgentRun, price: Price) -> float:
    return dollars(price, fresh=run.total_input(),
                   output=run.total_output())


def cost_cached(run: AgentRun, price: Price, hit: float = 1.0) -> float:
    """hit = share of the repeated tokens that the cache delivers."""
    if not 0 <= hit <= 1:
        raise ValueError("hit must be from 0 to 1")
    new = run.new_input()
    repeated = run.total_input() - new
    read = repeated * hit
    return dollars(price, write=new + repeated - read, read=read,
                   output=run.total_output())
# [end shape]


RUNS_PER_DAY = 100_000


def main() -> None:
    run = AgentRun()
    print(f"input per run:   {run.total_input():>7,} tokens")
    print(f"  new:           {run.new_input():>7,}")
    print(f"  repeated:      {run.total_input() - run.new_input():>7,}")
    print(f"output per run:  {run.total_output():>7,} tokens")
    print()
    print(f"{'US dollars per day':<25}" + "".join(
        f"{name:>17}" for name in PRICES))
    rows = [
        ("no cache", lambda p: cost_plain(run, p)),
        ("cache, 100% hits", lambda p: cost_cached(run, p)),
        ("cache, 80% hits", lambda p: cost_cached(run, p, 0.8)),
        ("batch, no cache", lambda p: cost_plain(run, p) / 2),
        ("batch, cache, 100% hits", lambda p: cost_cached(run, p) / 2),
    ]
    for label, cost in rows:
        print(f"{label:<25}" + "".join(
            f"{cost(p) * RUNS_PER_DAY:>17,.0f}" for p in PRICES.values()))


if __name__ == "__main__":
    main()
