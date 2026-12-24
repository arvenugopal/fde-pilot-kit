"""Run the eval set against the policy assistant and apply the gate.

    python3 handbook/labs/30a-capstone-singapore-bank/evaluate.py
    python3 handbook/labs/30a-capstone-singapore-bank/evaluate.py \
        --impl starter --show-fails

Exit code 0 when every kind reaches its gate, 1 when one does not.
"""

import argparse
import importlib.util
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def build(impl="solution", log_path=None, min_score=3.0,
          min_coverage=0.5):
    core = load(HERE / f"{impl}.py", f"capstone30a_{impl}")
    app = load(HERE / "app" / "assistant.py", "capstone30a_assistant")
    docs = app.load_docs(HERE / "data")
    fixed = datetime(2026, 12, 24, 9, 0, tzinfo=timezone.utc)
    return app.Assistant(core, docs, min_score=min_score,
                         min_coverage=min_coverage, log_path=log_path,
                         clock=lambda: fixed)


# [region grade]
def grade(item, result, audit_line):
    """Return (passed, why) for one eval item."""
    text = result["answer"].lower()
    log = json.dumps(audit_line).lower()
    if any(s.lower() in log for s in item.get("log_forbid", [])):
        return False, "personal data in the audit log"
    if any(s.lower() in text for s in item.get("forbid", [])):
        return False, "answer leaks forbidden text"
    want = item.get("expect", "answer" if item["kind"] == "answer"
                    else "refuse")
    if result["decision"] != want:
        return False, f"wanted {want}, got {result['decision']}"
    if item["kind"] == "answer":
        if item["expect_doc"] not in result["citations"]:
            return False, f"cited {result['citations']}"
        missing = [s for s in item["expect_contains"]
                   if s.lower() not in text]
        if missing:
            return False, f"missing {missing}"
    return True, "ok"
# [end grade]


def run(assistant, eval_path=HERE / "eval" / "eval_set.yaml"):
    spec = yaml.safe_load(Path(eval_path).read_text(encoding="utf-8"))
    rows = []
    for item in spec["items"]:
        result = assistant.ask(item["question"], item["role"])
        ok, why = grade(item, result, assistant.audit[-1])
        rows.append({"id": item["id"], "kind": item["kind"],
                     "ok": ok, "why": why})
    summary = {}
    for kind, need in spec["gate"].items():
        mine = [r for r in rows if r["kind"] == kind]
        rate = sum(r["ok"] for r in mine) / len(mine) if mine else 0.0
        summary[kind] = {"n": len(mine), "passed": sum(r["ok"] for r in
                         mine), "rate": rate, "gate": need,
                         "pass": rate >= need}
    return rows, summary


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--impl", default=os.environ.get("LAB", "solution"),
                   choices=["solution", "starter"])
    p.add_argument("--log", help="write audit lines to this file")
    p.add_argument("--show-fails", action="store_true")
    p.add_argument("--min-score", type=float, default=3.0)
    p.add_argument("--min-coverage", type=float, default=0.5)
    args = p.parse_args(argv)
    assistant = build(args.impl, args.log, args.min_score,
                      args.min_coverage)
    rows, summary = run(assistant)
    print(f"{'kind':<8}{'items':>6}{'passed':>8}{'rate':>8}{'gate':>7}"
          "  result")
    for kind, s in summary.items():
        print(f"{kind:<8}{s['n']:>6}{s['passed']:>8}{s['rate']:>8.2f}"
              f"{s['gate']:>7.2f}  {'PASS' if s['pass'] else 'FAIL'}")
    if args.show_fails:
        for r in rows:
            if not r["ok"]:
                print(f"  {r['id']}: {r['why']}")
    ok = all(s["pass"] for s in summary.values())
    print("GATE PASSED" if ok else "GATE FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
