"""Guardrails that are on by default: PII masking, injection screening, audit log."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .audit import AuditLog, verify
from .injection import Verdict, screen
from .pii import PIIResult, mask

__all__ = ["Guardrails", "GuardResult", "AuditLog", "verify", "screen", "mask", "Verdict", "PIIResult"]

BLOCK_MESSAGE = "I can't help with that request. It looks like an attempt to change how this assistant works."


@dataclass
class GuardResult:
    text: str
    blocked: bool = False
    pii: list[str] = field(default_factory=list)
    injection: list[str] = field(default_factory=list)


class Guardrails:
    def __init__(self, cfg: dict[str, Any], audit_target: str | None = None):
        self.cfg = cfg
        self.extra_pii = cfg.get("extra_pii_patterns") or {}
        self.extra_inj = [tuple(r) for r in (cfg.get("injection_patterns") or [])]
        self.threshold = int(cfg.get("injection_threshold", 3))
        self.audit = AuditLog(audit_target if audit_target is not None else cfg.get("audit_log"))

    def check_input(self, text: str) -> GuardResult:
        res = GuardResult(text)
        if self.cfg.get("injection_check", True):
            v = screen(text, self.threshold, self.extra_inj)
            res.injection = v.reasons
            if v.flagged and self.cfg.get("block_on_injection", True):
                res.blocked = True
        if self.cfg.get("pii_masking", True):
            m = mask(text, self.extra_pii)
            res.text, res.pii = m.text, m.kinds
        return res

    def check_context(self, passages: list[str]) -> list[bool]:
        """True for passages that are safe to show the model."""
        if not (self.cfg.get("injection_check", True) and self.cfg.get("screen_context", True)):
            return [True] * len(passages)
        return [not screen(p, self.threshold, self.extra_inj).flagged for p in passages]

    def check_output(self, text: str) -> GuardResult:
        if not self.cfg.get("pii_masking", True):
            return GuardResult(text)
        m = mask(text, self.extra_pii)
        return GuardResult(m.text, pii=m.kinds)
