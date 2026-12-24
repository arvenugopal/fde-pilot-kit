"""Check the other numbers in the text of Chapter 10."""
from agent_cost import AgentRun, cost_cached, cost_plain
from prices import PRICES, SMALL, dollars


def main() -> None:
    run = AgentRun()
    for name, price in PRICES.items():
        plain, cached = cost_plain(run, price), cost_cached(run, price)
        print(f"{name}: plain {plain:.4f}, cached {cached:.4f} per run,"
              f" minus {1 - cached / plain:.0%}; per 30 days"
              f" {plain * 3e6:,.0f} and {cached * 3e6:,.0f}")
    p = PRICES["claude-sonnet-5-6"]
    print("output cost per run", dollars(p, output=2_000),
          "of cached", round(dollars(p, output=2_000)
                             / cost_cached(run, p), 2))
    extra = run.new_input() * 1.5 * 0.25 / 1e6 * 1e5
    print("Gemini, if writes cost 1.25x: plus", f"{extra:.2f}", "per day")
    print("30% more tokens for one vendor:",
          round(cost_plain(run, p) * 1.3 * 1e5))
    full = 8192 * 8192
    lora = 2 * 8192 * 16
    print(f"LoRA rank 16: {lora:,} of {full:,} = {lora / full:.2%}")
    for name, q in (("sonnet", p), ("small", SMALL["gpt-6-luna"])):
        c = dollars(q, fresh=2_000_000 * 1_500, output=2_000_000 * 200)
        print(f"2 million documents, {name}: {c:,.0f}, batch {c / 2:,.0f}")
    write_once = 2.50 + 0.10
    print("5 min cache, 2 uses:", write_once, "against", 2 * 2.0)
    print("1 h cache, 2 uses:", 4 + 0.10, "against 4.0;",
          "3 uses:", 4 + 0.20, "against 6.0")
    small, mid = 0.0005 + 0.12 * 1.0, 0.01 + 0.04 * 1.0
    print(f"cost with mistakes: {small:.4f} and {mid:.4f},"
          f" factor {small / mid:.1f}")
    one = dollars(p, fresh=10_000, output=1_000)
    hit = dollars(p, fresh=1_000, read=9_000, output=1_000)
    print(f"check yourself: {one * 50_000:,.0f}; {hit:.4f},"
          f" {1 - hit / one:.0%} less;"
          f" LoRA rank 8: {2 * 4096 * 8:,} = {2 * 8 / 4096:.2%}")
    print("batch filling in 40 ms:", 50 * 0.04, "and", 1_000 * 0.04)
    print("gpt-oss-120b weights at 4.25 bits:", round(117 * 4.25 / 8, 1))
    print("3,000 in + 400 out:", dollars(p, fresh=3_000, output=400),
          dollars(SMALL["gpt-6-luna"], fresh=3_000, output=400))


if __name__ == "__main__":
    main()
