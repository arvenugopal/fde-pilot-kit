"""Command line.

  python3 -m council run E-2027-008
  python3 -m council eval
  python3 -m council eval --model claude     (needs a key, costs money)
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from council.adapters import VENDORS
from council.audit import Audit
from council.evaluate import evaluate, search_score, table
from council.fakes import CarefulFake, CarelessFake
from council.intake import CaseError
from council.model import ModelError
from council.pipeline import load_calendar, prepare
from council.rules import RuleBook

DATA = Path(__file__).resolve().parent.parent / "data"
MODELS = {"careful": CarefulFake, "careless": CarelessFake, **VENDORS}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="council")
    parser.add_argument("command", choices=["run", "eval"])
    parser.add_argument("case_id", nargs="?")
    parser.add_argument("--model", choices=MODELS)
    parser.add_argument("--audit", type=Path, help="file for the audit log")
    args = parser.parse_args(argv)
    try:
        return work(parser, args)
    except (CaseError, ImportError, ModelError) as error:
        parser.error(f"{error}")        # a clear line, no traceback


def work(parser: argparse.ArgumentParser, args: argparse.Namespace) -> int:
    if args.command == "eval":
        names = [args.model] if args.model else ["careful", "careless"]
        scores = {n: evaluate(DATA, MODELS[n]()) for n in names}
        print(table(scores))
        for name, score in scores.items():
            print(f"\nLook at these ({name}):")
            print("\n".join(f"  {miss}" for miss in score.misses))
        hits, size, missed = search_score(DATA)
        print(f"\nRule search: right section in the top 3 for {hits} of "
              f"{size} questions")
        print("\n".join(f"  missed: {question}" for question in missed))
        return 0
    if not re.fullmatch(r"E-\d{4}-\d{3}", args.case_id or ""):
        parser.error("give a case id such as E-2027-008")
    package = prepare(
        DATA / "cases" / args.case_id, MODELS[args.model or "careful"](),
        RuleBook.load(DATA / "rules" / "event_rules.md"),
        load_calendar(DATA / "calendar.json"), Audit(args.audit))
    print(package.page)
    if package.letter:
        print("\n" + "=" * 76 + "\n" + package.letter)
    return 0


if __name__ == "__main__":
    sys.exit(main())
