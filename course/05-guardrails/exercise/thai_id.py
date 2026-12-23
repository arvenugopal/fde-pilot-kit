"""Module 05 exercise: a checksummed national ID detector."""

from __future__ import annotations

from fdekit.guardrails.pii import Detector


def thai_id_ok(number: str) -> bool:
    raise NotImplementedError("module 05: implement thai_id_ok()")


def detector() -> Detector:
    raise NotImplementedError("module 05: implement detector()")
