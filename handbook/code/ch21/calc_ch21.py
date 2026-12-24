"""Numbers of Chapter 21 that are not in the other outputs."""

if __name__ == "__main__":
    print(f"pages in 1M tokens: {555_000 / 500:.0f}")
    print(f"break-even, review 1.50, error 20: {1.5 / 20:.1%}")
    print(f"break-even, review 1, error 25: {1 / 25:.1%}")
    print(f"review cost, 2 minutes at 45 euros per hour: {45 * 2 / 60:.2f}")
    print(f"automatic at threshold 0.9: {240 / 400:.0%}")
    print(f"tries, 3 by us times 3 by the SDK: {3 * 3}")
    print(f"plan in minutes: {5 + 5 + 30 + 10 + 10}")
    rates = [0.001, 0.027, 0.243, 0.729]        # 0 to 3 of 3 at 90%
    for drop in (1, 2):
        chance = sum(rates[old] * rates[new] for old in range(4)
                     for new in range(4) if old - new >= drop)
        print(f"chance of a drop of {drop} or more trials: {chance:.1%}")
