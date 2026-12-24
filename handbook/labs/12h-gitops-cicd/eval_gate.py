"""Eval gate for the policy assistant: the CI step before any deploy.

It asks every golden question and checks the source id in the answer.
Exit code 1 when the pass rate is below --min-pass-rate, so the pipeline
stops before it builds or deploys a worse model or prompt.

Run:  python3 handbook/labs/12h-gitops-cicd/eval_gate.py
"""

import argparse
import importlib.util
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
APP = HERE.parent / "12f-containers" / "app" / "main.py"


def load_app():
    spec = importlib.util.spec_from_file_location("policy_app_gate", APP)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# [region gate]
def run_gate(golden_path: Path) -> tuple[float, list[str]]:
    app = load_app()
    cases = yaml.safe_load(golden_path.read_text())
    failures = []
    for case in cases:
        got = app.fake_model(case["question"]).sources
        want = [] if case["source"] == "none" else [case["source"]]
        if got != want:
            failures.append(f"{case['question']!r}: want {want}, got {got}")
    return (len(cases) - len(failures)) / len(cases), failures
# [end gate]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--golden", default=str(HERE / "evals" / "golden.yaml"))
    ap.add_argument("--min-pass-rate", type=float, default=0.9)
    args = ap.parse_args(argv)
    rate, failures = run_gate(Path(args.golden))
    for f in failures:
        print("FAIL", f)
    verdict = "PASS" if rate >= args.min_pass_rate else "BLOCK"
    print(f"eval gate: pass rate {rate:.0%}, "
          f"minimum {args.min_pass_rate:.0%} -> {verdict}")
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
