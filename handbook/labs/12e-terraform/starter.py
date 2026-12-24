"""Lab: read a Terraform plan and flag risky changes (your exercise).

Terraform can print a plan as JSON:

    terraform plan -out tfplan
    terraform show -json tfplan > plan.json

parse_plan_json(plan) counts what the plan will do. risky_changes(summary)
lists every delete and every replace, so a person reads them before
anyone types "apply". The sample plan in this folder is invented.

Run:  python3 handbook/labs/12e-terraform/solution.py [plan.json]
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KINDS = ("create", "update", "delete", "replace", "read", "no-op")


# [region action]
def action_of(actions: list[str]) -> str:
    """Turn Terraform's actions list into one word."""
    # TODO: ["create","delete"] in either order is "replace".
    # One known word (see KINDS) is itself. Else raise ValueError.
    raise NotImplementedError("action_of: map the actions list to one word")
# [end action]


# [region parse]
def parse_plan_json(plan: dict) -> dict:
    """Count the changes and keep the address and action of each one."""
    # TODO: loop over plan["resource_changes"]. For each, use
    # action_of(rc["change"]["actions"]), add 1 to counts, and keep
    # address, action and rc.get("action_reason", "") in changes.
    raise NotImplementedError("parse_plan_json: count create/update/delete/replace")
# [end parse]


# [region risky]
def risky_changes(summary: dict) -> list[str]:
    """Deletes and replaces lose data or cause downtime: show them."""
    # TODO: return one line per delete or replace, for example
    # "REPLACE  aws_db_instance.vectors (replace_because_cannot_update)".
    raise NotImplementedError("risky_changes: list deletes and replaces")
# [end risky]


def main(argv: list[str]) -> int:
    path = Path(argv[0]) if argv else HERE / "sample_plan.json"
    summary = parse_plan_json(json.loads(path.read_text()))
    c = summary["counts"]
    print(f"Plan: {c['create']} to add, {c['update']} to change, "
          f"{c['delete']} to destroy, {c['replace']} to replace.")
    print(f"      ({c['read']} data read, {c['no-op']} unchanged)")
    risky = risky_changes(summary)
    print(f"Risky changes: {len(risky)}")
    for line in risky:
        print("  " + line)
    return 1 if risky else 0


if __name__ == "__main__":
    code = main(sys.argv[1:])
    sys.exit(code if sys.argv[1:] else 0)
