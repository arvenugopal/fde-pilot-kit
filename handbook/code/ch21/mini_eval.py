"""Problem 8: a small eval runner that can stop a release."""
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass

# [region runner]
Check = Callable[[str], bool]


@dataclass(frozen=True)
class Case:
    id: str
    question: str
    check: Check
    tag: str = "all"


def contains(*needed: str) -> Check:
    return lambda answer: all(
        word.casefold() in answer.casefold() for word in needed)


def run_eval(system: Callable[[str], str], cases: list[Case],
             trials: int = 3) -> dict[str, float]:
    """Case id -> share of trials that passed."""
    rates = {}
    for case in cases:
        passed = 0
        for _ in range(trials):
            try:
                passed += bool(case.check(system(case.question)))
            except Exception as error:      # a crash is a failed trial
                print(f"{case.id}: {error!r}")
        rates[case.id] = passed / trials
    return rates


def by_tag(rates: dict[str, float], cases: list[Case]) -> dict[str, float]:
    groups: dict[str, list[float]] = defaultdict(list)
    for case in cases:
        groups[case.tag].append(rates[case.id])
    return {tag: sum(r) / len(r) for tag, r in groups.items()}


def worse(old: dict[str, float], new: dict[str, float],
          noise: float = 0.34) -> list[str]:
    """Clear drops. One lost trial of three can be chance."""
    return [name for name, rate in old.items()
            if new.get(name, 0.0) < rate - noise]
# [end runner]
