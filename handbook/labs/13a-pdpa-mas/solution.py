"""Lab 13a: Singapore and Malaysia rules as code (worked answer).

Four small tools an FDE uses on a regulated AI project:
  nric_valid      check the format and check letter of an NRIC or FIN
  mask_nric       keep only the last 4 characters of NRIC-like tokens
  retention_due   list records past their retention period
  evidence_gaps   list controls whose evidence file is missing

Not legal advice. The NRIC check-letter method is not published by the
government. The tables below follow open community write-ups (see the
chapter's sources). The M table is not confirmed: test it on real data
from your client before you rely on it.

Run: python3 handbook/labs/13a-pdpa-mas/solution.py
"""

import re
from datetime import date, timedelta
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent

# [region nric]
WEIGHTS = (2, 7, 6, 5, 4, 3, 2)
TABLES = {
    # prefix: (offset added to the sum, letters for remainder 0..10)
    "S": (0, "JZIHGFEDCBA"),
    "T": (4, "JZIHGFEDCBA"),
    "F": (0, "XWUTRQPNMLK"),
    "G": (4, "XWUTRQPNMLK"),
    "M": (3, "KLJNPQRTUWX"),  # community table, not confirmed
}
SHAPE = re.compile(r"^[STFGM]\d{7}[A-Z]$")


def check_letter(prefix, digits):
    """Return the check letter for a prefix and 7 digits."""
    offset, letters = TABLES[prefix]
    total = sum(int(d) * w for d, w in zip(digits, WEIGHTS)) + offset
    return letters[total % 11]


def nric_valid(s):
    """True if s looks like an NRIC/FIN and its check letter fits."""
    if not isinstance(s, str):
        return False
    s = s.strip().upper()
    if not SHAPE.match(s):
        return False
    return check_letter(s[0], s[1:8]) == s[8]
# [end nric]


# [region mask]
# Mask by shape, not by checksum: an id with a typo is still personal data.
TOKEN = re.compile(r"\b[STFGMstfgm]\d{7}[A-Za-z]\b")


def mask_nric(text):
    """Replace each NRIC-like token with *****567A (last 4 kept)."""
    return TOKEN.sub(lambda m: "*****" + m.group(0)[-4:].upper(), text)
# [end mask]


# [region retention]
def retention_due(records, days, today):
    """Ids of records older than `days`, unless on legal hold.

    records: list of dicts with "id", "created" (YYYY-MM-DD) and an
    optional "hold" flag. A record is due on created + days.
    """
    if isinstance(today, str):
        today = date.fromisoformat(today)
    due = []
    for r in records:
        created = date.fromisoformat(r["created"])
        if r.get("hold"):
            continue
        if created + timedelta(days=days) <= today:
            due.append(r["id"])
    return sorted(due)
# [end retention]


# [region gaps]
def evidence_gaps(controls, evidence_dir_listing):
    """List (control_id, missing_path) pairs, sorted.

    controls: list of dicts with "id" and "evidence" (list of paths).
    evidence_dir_listing: the file paths that exist, like the output
    of `find evidence -type f`.
    """
    present = {p.strip().lstrip("./") for p in evidence_dir_listing}
    gaps = []
    for c in controls:
        for path in c.get("evidence", []):
            if path.lstrip("./") not in present:
                gaps.append((c["id"], path))
    return sorted(gaps)
# [end gaps]


def load_controls(path=HERE / "controls.yaml"):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)["controls"]


def listing(folder=HERE / "evidence"):
    return sorted(
        "evidence/" + p.relative_to(folder).as_posix()
        for p in folder.rglob("*") if p.is_file()
    )


def main():
    print("1. NRIC/FIN check (invented numbers)")
    for s in ["S1234567D", "S1234567A", "T0123456G", "G7654321L",
              "M2468024P", "X1234567A"]:
        print(f"   {s}  valid={nric_valid(s)}")

    print("2. Masking")
    text = "Customer S1234567D called about card ending 4421."
    print("   " + mask_nric(text))

    print("3. Retention: chat logs kept 30 days")
    logs = [
        {"id": "log-001", "created": "2026-10-01"},
        {"id": "log-002", "created": "2026-11-20"},
        {"id": "log-003", "created": "2026-10-15", "hold": True},
        {"id": "log-004", "created": "2026-11-24"},
    ]
    print("   due:", retention_due(logs, 30, "2026-12-24"))

    print("4. Evidence gaps")
    controls = load_controls()
    gaps = evidence_gaps(controls, listing())
    print(f"   {len(controls)} controls, {len(gaps)} missing files")
    for cid, path in gaps:
        print(f"   {cid}  {path}")


if __name__ == "__main__":
    main()
