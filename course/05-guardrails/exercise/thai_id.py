"""Module 05 exercise: a checksummed national ID detector."""

from __future__ import annotations

import re

from fdekit.guardrails.pii import Detector


def thai_id_ok(number: str) -> bool:
    digits = re.sub(r"\D", "", number)
    if len(digits) != 13:
        return False
    total = sum(int(d) * (13 - i) for i, d in enumerate(digits[:12]))
    return (11 - total % 11) % 10 == int(digits[12])


def detector() -> Detector:
    pattern = re.compile(r"\b\d-?\d{4}-?\d{5}-?\d{2}-?\d\b")
    return Detector("TH_ID", pattern, lambda v: thai_id_ok(v))
