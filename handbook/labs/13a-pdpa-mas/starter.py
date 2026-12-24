"""Lab 13a: Singapore and Malaysia rules as code (your exercise).

Four small tools an FDE uses on a regulated AI project:
  nric_valid      check the format and check letter of an NRIC or FIN
  mask_nric       keep only the last 4 characters of NRIC-like tokens
  retention_due   list records past their retention period
  evidence_gaps   list controls whose evidence file is missing

Not legal advice. The NRIC check-letter method is not published by the
government. The tables below follow open community write-ups (see the
chapter's sources). The M table is not confirmed: test it on real data
from your client before you rely on it.

Fill in the TODO functions, then run:
  python3 -m pytest handbook/labs/13a-pdpa-mas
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
    # TODO: weight the 7 digits by WEIGHTS, add the offset,
    # take the sum mod 11 and pick that letter.
    raise NotImplementedError("TODO: sum*weights+offset, mod 11")


def nric_valid(s):
    """True if s looks like an NRIC/FIN and its check letter fits."""
    # TODO: match SHAPE first, then compare s[8]
    # with check_letter(s[0], s[1:8]).
    raise NotImplementedError("TODO: SHAPE, then check_letter")
# [end nric]


# [region mask]
# Mask by shape, not by checksum: an id with a typo is still personal data.
TOKEN = re.compile(r"\b[STFGMstfgm]\d{7}[A-Za-z]\b")


def mask_nric(text):
    """Replace each NRIC-like token with *****567A (last 4 kept)."""
    # TODO: use TOKEN.sub; keep the last 4 characters
    # behind five stars.
    raise NotImplementedError("TODO: TOKEN.sub, keep last 4")
# [end mask]


# [region retention]
def retention_due(records, days, today):
    """Ids of records older than `days`, unless on legal hold.

    records: list of dicts with "id", "created" (YYYY-MM-DD) and an
    optional "hold" flag. A record is due on created + days.
    """
    # TODO: due when created + days <= today
    # and the record has no hold; sort the ids.
    raise NotImplementedError("TODO: created + days <= today")
# [end retention]


# [region gaps]
def evidence_gaps(controls, evidence_dir_listing):
    """List (control_id, missing_path) pairs, sorted.

    controls: list of dicts with "id" and "evidence" (list of paths).
    evidence_dir_listing: the file paths that exist, like the output
    of `find evidence -type f`.
    """
    # TODO: for each control, each evidence path that is
    # not in the listing is a (id, path) gap.
    raise NotImplementedError("TODO: paths not in the listing")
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
