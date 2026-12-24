"""All numbers of Chapter 8. Run it to check the text."""


def all_steps_right(p: float, steps: int) -> float:
    return p ** steps


def with_check_and_one_retry(p: float, steps: int) -> float:
    """A perfect check after each step, and one independent second try."""
    return (1 - (1 - p) ** 2) ** steps


def input_tokens(steps: int, start: int, per_step: int) -> int:
    """Each model call reads the whole history again."""
    return sum(start + i * per_step for i in range(steps))


if __name__ == "__main__":
    for n in (5, 10, 20):
        print(f"95% per step, {n} steps: {all_steps_right(.95, n):.0%}")
    print(f"99% per step, 10 steps: {all_steps_right(.99, 10):.0%}")
    print("95%, check, one retry, 10 steps: "
          f"{with_check_and_one_retry(.95, 10):.1%}")
    small = input_tokens(10, 3000, 1500)
    big = input_tokens(20, 3000, 1500)
    print(f"input tokens, 10 steps: {small:,}, 20 steps: {big:,}, "
          f"factor {big / small:.1f}")
    print(f"history at the last of 10 calls: {3000 + 9 * 1500:,}")
    print(f"tool text is {1500 * 45 / small:.0%} of the 10-step input")
    print(f"integrations, 4 apps and 6 systems: {4 * 6} or {4 + 6}")
    print(f"multi-agent vs one agent, tokens: {15 / 4:.2f}x")
