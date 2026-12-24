"""Run the agent scenarios and exit 1 if the gate fails. Use it in CI.

    python3 handbook/labs/31b-production-agents-mcp/evalgate.py
    python3 handbook/labs/31b-production-agents-mcp/evalgate.py --unsafe
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from service import policy  # noqa: E402
from service.config import DATA  # noqa: E402
from service.evaluate import run_eval  # noqa: E402
from service.planner import ScriptedPlanner  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", default=str(HERE / "data/scenarios.yaml"))
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--unsafe", action="store_true",
                    help="break the policy on purpose: risky tools run "
                    "without approval, to see the gate catch it")
    args = ap.parse_args(argv)
    if args.unsafe:
        policy.authorize = lambda role, tool, risky, a, user: "allow"
        import service.agent as agent_module
        agent_module.authorize = policy.authorize
    summary, rows, fails = run_eval(args.scenarios, DATA, ScriptedPlanner())
    for r in rows:
        if args.verbose or not r["passed"]:
            mark = "PASS" if r["passed"] else "FAIL"
            print(f"{mark} {r['id']:<16} {r['status']:<17} "
                  f"{','.join(r['called']) or '-'}")
    for name, value in summary.items():
        print(f"{name:<19} {value}")
    if fails:
        print("GATE FAILED: " + "; ".join(fails))
        return 1
    print("GATE PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
