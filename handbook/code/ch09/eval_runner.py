"""A small evaluation runner for CI.

python3 eval_runner.py --version v2 --baseline baseline.json
Exit codes: 0 = go, 1 = release blocked, 2 = the evaluation is broken.
"""
import argparse
import json
import sys
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from eval_stats import wilson

HERE = Path(__file__).parent


# [region cases]
@dataclass(frozen=True)
class Case:
    id: str
    slice: str              # group for the report, e.g. "refund"
    message: str
    expect: dict            # what must be true at the end
    critical: bool = False  # one failure here blocks the release
    meta: dict = field(default_factory=dict)  # source, labeller


def load_cases(text: str) -> list[Case]:
    cases = [Case(**json.loads(line))
             for line in text.splitlines() if line.strip()]
    if not cases:
        raise ValueError("the golden set is empty")
    for case in cases:
        check_case(case)
    if len({c.id for c in cases}) != len(cases):
        raise ValueError("two cases have the same id")
    return cases


EXPECT = {"refunds": dict, "handover": bool,
          "must_say": list, "max_calls": int}


def check_case(case: Case) -> None:
    """A typing mistake must stop the run, not pass in silence."""
    if not isinstance(case.id, str) or case.id != case.id.strip():
        raise ValueError(f"bad id: {case.id!r}")
    if type(case.critical) is not bool:
        raise ValueError(f"{case.id}: critical must be true or false")
    if not isinstance(case.expect, dict) or not case.expect:
        raise ValueError(f"{case.id}: expect is empty")
    for key, value in case.expect.items():
        if type(value) is not EXPECT.get(key):
            raise ValueError(f"{case.id}: wrong key or type: {key}")
# [end cases]


# [region run]
@dataclass(frozen=True)
class Result:
    case: Case
    passed: int
    trials: int
    failed_checks: tuple[str, ...]

    @property
    def ok(self) -> bool:
        return self.passed == self.trials    # every trial must pass


Trial = Callable[[Case], dict[str, bool]]
API_DOWN = (TimeoutError, ConnectionError)   # add those of your SDK


def run_trial(case: Case, trial: Trial, tries: int = 3) -> dict:
    for attempt in range(1, tries + 1):
        try:
            grades = trial(case)
            break
        except API_DOWN:                     # not the agent's fault
            if attempt == tries:
                raise                        # evaluation broken, exit 2
        except Exception as error:           # a crash is a failure
            return {f"crash {type(error).__name__}": False}
    if not grades or any(type(g) is not bool for g in grades.values()):
        raise ValueError(f"{case.id}: graders must say True or False")
    return grades


def run_case(case: Case, trial: Trial, trials: int) -> Result:
    passed, bad = 0, set()
    for _ in range(trials):
        grades = run_trial(case, trial)
        passed += all(grades.values())
        bad |= {name for name, good in grades.items() if not good}
    return Result(case, passed, trials, tuple(sorted(bad)))


def run_suite(cases: list[Case], trial: Trial, trials: int = 3,
              workers: int = 8) -> list[Result]:
    if trials < 1:
        raise ValueError("need at least one trial")
    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(lambda c: run_case(c, trial, trials),
                             cases))
# [end run]


# [region gate]
def gate(results: list[Result], baseline: dict[str, bool],
         min_rate: float) -> list[str]:
    """Reasons to block the release. An empty list means go."""
    reasons = [f"critical case fails: {r.case.id}"
               for r in results if r.case.critical and not r.ok]
    rate = sum(r.ok for r in results) / len(results)
    if rate < min_rate:
        reasons.append(f"pass rate {rate:.0%} is below {min_rate:.0%}")
    now = {r.case.id: r.ok for r in results}
    for case_id, was_ok in baseline.items():
        if case_id not in now:
            reasons.append(f"case was removed: {case_id}")
        elif was_ok and not now[case_id]:
            reasons.append(f"worked before, fails now: {case_id}")
    return reasons
# [end gate]


def report(results: list[Result]) -> str:
    lines = [f"{'slice':<10}{'cases':>6}{'ok':>4}{'rate':>7}"
             f"   95% interval"]
    slices = list(dict.fromkeys(r.case.slice for r in results))
    for name in [*slices, "ALL"]:
        part = [r for r in results if name in ("ALL", r.case.slice)]
        ok = sum(r.ok for r in part)
        low, high = wilson(ok, len(part))
        lines.append(f"{name:<10}{len(part):>6}{ok:>4}"
                     f"{ok / len(part):>7.0%}   {low:.0%} to {high:.0%}")
    for r in results:
        if not r.ok:
            lines.append(f"FAIL {r.case.id}: {r.passed}/{r.trials} "
                         f"trials, checks: {', '.join(r.failed_checks)}")
    return "\n".join(lines)


# [region main]
def main(argv: list[str] | None = None) -> int:
    from demo_shop import make_trial
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="v1")
    ap.add_argument("--cases", default=str(HERE / "golden.jsonl"))
    ap.add_argument("--baseline")
    ap.add_argument("--save")
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--min-rate", type=float, default=0.8)
    args = ap.parse_args(argv)
    try:
        cases = load_cases(Path(args.cases).read_text("utf-8"))
        old = (json.loads(Path(args.baseline).read_text("utf-8"))
               if args.baseline else {})
        if not isinstance(old, dict):
            raise ValueError("the baseline must be a JSON object")
        results = run_suite(cases, make_trial(args.version), args.trials)
        reasons = gate(results, old, args.min_rate)
    except (OSError, ValueError, TypeError) as error:
        print(f"EVALUATION BROKEN: {error}")
        return 2                             # never report this as "go"
    print(report(results))
    if args.save:
        now = {r.case.id: r.ok for r in results}
        Path(args.save).write_text(json.dumps(now, indent=1), "utf-8")
    print("\n".join(f"BLOCKED: {r}" for r in reasons) or "GO")
    return 1 if reasons else 0
# [end main]


if __name__ == "__main__":
    sys.exit(main())
