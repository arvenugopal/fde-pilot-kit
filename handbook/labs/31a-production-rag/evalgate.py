"""Run the golden set and exit 1 if the gate fails. Use it in CI.

    python3 handbook/labs/31a-production-rag/evalgate.py
    python3 handbook/labs/31a-production-rag/evalgate.py --no-screen
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from service.config import Settings  # noqa: E402
from service.engine import RagService  # noqa: E402
from service.evaluate import run_eval  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--golden", default=str(HERE / "data/golden.yaml"))
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--no-screen", action="store_true",
                    help="switch off the injection screen (to see why)")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args(argv)
    env = {"RAG_API_KEYS": json.dumps({"eval-key-0000000001": {}}),
           "RAG_SCREEN_INJECTION": "0" if args.no_screen else "1",
           "RAG_LOG_LEVEL": "WARNING", "RAG_CACHE_SIZE": "0"}
    svc = RagService(Settings.from_env(env))
    svc.reindex()
    logging.getLogger("rag").setLevel(logging.WARNING)
    summary, results, fails = run_eval(svc, args.golden, args.k)
    for r in results:
        if args.verbose or not r.passed:
            mark = "PASS" if r.passed else "FAIL"
            print(f"{mark} {r.id:<9} {r.kind:<7} {r.reason}")
    for name, value in summary.items():
        print(f"{name:<18} {value}")
    if fails:
        print("GATE FAILED: " + "; ".join(fails))
        return 1
    print("GATE PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
