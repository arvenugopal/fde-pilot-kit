"""Module 07 exercise: add a warranty tool and a business rule to the support agent."""

from __future__ import annotations

from datetime import date

from fdekit.apps.base import Result
from fdekit.apps.support import SupportAgent

WARRANTY_MONTHS = {"tent": 24, "sleeping bag": 24, "jacket": 24, "accessory": 12}
HUMAN_REVIEW_ABOVE = 300.0


class WarrantyAgent(SupportAgent):
    today = date(2026, 12, 23)

    def tool_check_warranty(self, order_id: str) -> dict:
        raise NotImplementedError("module 07: implement tool_check_warranty()")

    def _rules(self, message: str, trace: list) -> Result:
        # handle warranty and fault messages here, then fall back to the toolkit's rules
        return super()._rules(message, trace)

    def _enforce_policy(self, message: str, trace: list, res: Result) -> None:
        super()._enforce_policy(message, trace, res)
