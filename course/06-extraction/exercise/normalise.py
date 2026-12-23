"""Module 06 challenge: clean extracted values before they reach the claims system."""

from __future__ import annotations

import re

YES = {"yes", "y", "true", "lodged", "made"}
NO = {"no", "n", "false", "not lodged", "none"}


def normalise(fields: dict) -> dict:
    out = dict(fields)
    pr = out.get("police_report")
    if isinstance(pr, str):
        v = pr.strip().lower()
        out["police_report"] = True if v in YES else False if v in NO else None
    reg = out.get("vehicle_reg")
    if isinstance(reg, str):
        out["vehicle_reg"] = re.sub(r"\s+", "", reg).upper()
    return out
