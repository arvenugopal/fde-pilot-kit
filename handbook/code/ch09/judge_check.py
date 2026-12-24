"""Check an LLM judge against human labels."""
from collections.abc import Sequence


# [region check]
def check_judge(human: Sequence[str], judge: Sequence[str]) -> dict:
    """Labels: 'fail' or 'pass', the judge may also say 'unknown'.
    We hunt failures: a failure that is found is a true positive."""
    if len(human) != len(judge):
        raise ValueError("need one judge label per human label")
    pairs = [(h, j) for h, j in zip(human, judge) if j != "unknown"]
    n = len(pairs)
    if n == 0:
        raise ValueError("the judge decided nothing")
    tp = pairs.count(("fail", "fail"))   # failure, found
    fn = pairs.count(("fail", "pass"))   # failure, missed
    fp = pairs.count(("pass", "fail"))   # false alarm
    tn = pairs.count(("pass", "pass"))   # good answer, left alone
    if tp + fn + fp + tn != n:
        raise ValueError("labels must be 'fail' or 'pass'")
    agree = (tp + tn) / n
    by_luck = ((tp + fn) * (tp + fp) + (tn + fp) * (tn + fn)) / n**2
    return {
        "tp": tp, "fn": fn, "fp": fp, "tn": tn,
        "unknown_rate": 1 - n / len(human),
        "agreement": agree,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
        "specificity": tn / (tn + fp) if tn + fp else None,
        "kappa": (agree - by_luck) / (1 - by_luck)
        if by_luck < 1 else None,
    }
# [end check]


# [region correct]
def corrected_fail_rate(
    flagged: float, recall: float, specificity: float
) -> float:
    """True failure rate, estimated from what an imperfect judge flags.
    All three are shares from 0 to 1."""
    if not all(0 <= x <= 1 for x in (flagged, recall, specificity)):
        raise ValueError("use shares from 0 to 1, not percent")
    power = recall + specificity - 1
    if power <= 0:
        raise ValueError("this judge is not better than guessing")
    return min(1.0, max(0.0, (flagged + specificity - 1) / power))
# [end correct]


def labels(tp: int, fn: int, fp: int, tn: int) -> tuple[list, list]:
    human = ["fail"] * (tp + fn) + ["pass"] * (fp + tn)
    judge = (["fail"] * tp + ["pass"] * fn
             + ["fail"] * fp + ["pass"] * tn)
    return human, judge


def show(name: str, r: dict) -> str:
    def pct(x):
        return "  n/a" if x is None else f"{x:5.1%}"
    return (f"{name:<16}{pct(r['agreement']):>9}{pct(r['precision']):>11}"
            f"{pct(r['recall']):>8}{pct(r['specificity']):>13}"
            + (f"{'n/a':>8}" if r["kappa"] is None
               else f"{r['kappa']:>8.2f}"))


if __name__ == "__main__":
    print(f"{'':<16}{'agreement':>9}{'precision':>11}{'recall':>8}"
          f"{'specificity':>13}{'kappa':>8}")
    print(show("our judge", check_judge(*labels(16, 4, 6, 74))))
    print(show("always 'pass'", check_judge(*labels(0, 20, 0, 80))))
