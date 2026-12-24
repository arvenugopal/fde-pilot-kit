"""Lab: read a Terraform plan and flag risky changes (worked answer).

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
    if sorted(actions) == ["create", "delete"]:
        return "replace"           # ["delete","create"] or the reverse
    if len(actions) == 1 and actions[0] in KINDS:
        return actions[0]
    raise ValueError(f"unknown actions {actions}")
# [end action]


# [region parse]
def parse_plan_json(plan: dict) -> dict:
    """Count the changes and keep the address and action of each one."""
    counts = {kind: 0 for kind in KINDS}
    changes = []
    for rc in plan.get("resource_changes", []):
        action = action_of(rc["change"]["actions"])
        counts[action] += 1
        changes.append({"address": rc["address"], "action": action,
                        "reason": rc.get("action_reason", "")})
    return {"counts": counts, "changes": changes}
# [end parse]


# [region risky]
def risky_changes(summary: dict) -> list[str]:
    """Deletes and replaces lose data or cause downtime: show them."""
    out = []
    for c in summary["changes"]:
        if c["action"] in ("delete", "replace"):
            why = f" ({c['reason']})" if c["reason"] else ""
            out.append(f"{c['action'].upper():8} {c['address']}{why}")
    return out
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
