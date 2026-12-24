"""Small model first, large model only when a check fails."""
from prices import PRICES, SMALL, dollars


# [region cascade]
def cascade(small: float, check: float, large: float,
            right_small: float, finds_wrong: float,
            false_alarm: float, right_on_hard: float,
            right_on_easy: float) -> dict[str, float]:
    """hard = the small model was wrong. easy = it was right."""
    rates = (right_small, finds_wrong, false_alarm,
             right_on_hard, right_on_easy)
    if not all(0 <= rate <= 1 for rate in rates):
        raise ValueError("rates must be from 0 to 1")
    hard = (1 - right_small) * finds_wrong      # good reason to go up
    easy = right_small * false_alarm            # false alarm
    missed = (1 - right_small) * (1 - finds_wrong)
    return {"escalated": hard + easy,
            "cost": small + check + (hard + easy) * large,
            "wrong": missed + hard * (1 - right_on_hard)
                     + easy * (1 - right_on_easy)}
# [end cascade]


WRONG_LARGE = 0.04          # the large model alone, all requests


def right_on_easy(right_small: float, right_on_hard: float) -> float:
    """Follows from the 4% above: total = hard part + easy part."""
    hard_part = (1 - right_small) * (1 - right_on_hard)
    return 1 - (WRONG_LARGE - hard_part) / right_small


def example(easy: float | None = None) -> tuple[dict[str, float], float]:
    small = dollars(SMALL["gpt-6-luna"], fresh=3_000, output=500)
    check = dollars(SMALL["gpt-6-luna"], fresh=3_600, output=20)
    large = dollars(PRICES["gpt-6.2-sol"], fresh=3_000, output=500)
    if easy is None:
        easy = right_on_easy(0.88, 0.90)
    result = cascade(small, check, large, right_small=0.88,
                     finds_wrong=0.75, false_alarm=0.10,
                     right_on_hard=0.90, right_on_easy=easy)
    return result, large


def main() -> None:
    n = 100_000
    result, large = example()
    print(f"{'per 100,000 requests':<32}{'dollars':>8}{'wrong':>7}"
          f"{'saved per extra mistake':>25}")
    print(f"{'large model only':<32}{large * n:>8,.0f}"
          f"{WRONG_LARGE * n:>7,.0f}")
    for label, easy in (("cascade", None),
                        ("cascade, bad on false alarms", 0.90)):
        r, _ = example(easy)
        saved = (large - r["cost"]) * n
        extra = (r["wrong"] - WRONG_LARGE) * n
        print(f"{label:<32}{r['cost'] * n:>8,.0f}{r['wrong'] * n:>7,.0f}"
              f"{saved / extra:>25.2f}")
    print(f"sent to the large model: {result['escalated']:.1%}")
    print(f"large model wrong on easy cases:"
          f" {1 - right_on_easy(0.88, 0.90):.1%}")


if __name__ == "__main__":
    main()
