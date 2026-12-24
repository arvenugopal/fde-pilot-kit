"""Check of the numbers in the text: a filter that stops 95 of 100."""


def one_gets_through(block_rate: float, tries: int) -> float:
    """Chance that at least one of some independent tries passes."""
    return 1 - block_rate ** tries


if __name__ == "__main__":
    for tries in (1, 10, 100):
        print(tries, f"{one_gets_through(0.95, tries):.1%}")
