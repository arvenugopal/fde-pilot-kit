"""Test a prompt like code: many cases, each one several times."""
from collections.abc import Callable
from dataclasses import dataclass


# [region runner]
@dataclass(frozen=True)
class Case:
    name: str
    text: str
    passes: Callable[[str], bool]
    must_pass: bool = False


def run_cases(ask: Callable[[str], str], cases: list[Case],
              repeats: int = 3) -> dict:
    """Each case runs several times, because answers can vary."""
    if repeats < 1:
        raise ValueError("run each case at least once")
    good, failed, unstable = 0, [], []
    for case in cases:
        hits = sum(case.passes(ask(case.text)) for _ in range(repeats))
        if hits == repeats:
            good += 1
        elif hits == 0:
            failed.append(case.name)
        else:
            unstable.append(case.name)
    blocked = [c.name for c in cases
               if c.must_pass and c.name in failed + unstable]
    return {"pass_rate": good / len(cases) if cases else 0.0,
            "failed": failed, "unstable": unstable,
            "blocked_by": blocked}
# [end runner]
