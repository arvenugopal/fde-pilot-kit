"""Module 07 exercise: add a warranty tool and a business rule to the support agent."""

from __future__ import annotations

import re
from datetime import date

from fdekit.apps.base import Result
from fdekit.apps.support import ORDER_ID, SupportAgent

WARRANTY_MONTHS = {"tent": 24, "sleeping bag": 24, "jacket": 24, "accessory": 12}
HUMAN_REVIEW_ABOVE = 300.0
FAULT = re.compile(
    r"\b(warranty|faulty|fault|broken|broke|snapped|torn|leak(s|ing)?|defect(ive)?|stopped working)\b", re.I
)


def _months_between(start: date, end: date) -> int:
    months = (end.year - start.year) * 12 + (end.month - start.month)
    return months - (1 if end.day < start.day else 0)


class WarrantyAgent(SupportAgent):
    today = date(2026, 12, 23)

    def tool_check_warranty(self, order_id: str) -> dict:
        found = self.tool_get_order(order_id)
        order = found.get("order")
        if not order:
            return {"error": f"no order {order_id}"}
        if not order.get("delivered_on"):
            return {"error": f"order {order['order_id']} has not been delivered yet"}
        months = _months_between(date.fromisoformat(order["delivered_on"]), self.today)
        limit = WARRANTY_MONTHS.get(order.get("category", ""), 12)
        return {"in_warranty": months < limit, "months": months}

    def _rules(self, message: str, trace: list) -> Result:
        oid = ORDER_ID.search(message.upper())
        if not (FAULT.search(message) and oid) or self._is_escalation(message):
            return super()._rules(message, trace)
        order = self.call("get_order", {"order_id": oid.group(1)}, trace).get("order")
        if not order:
            return Result(
                f"I can't find order {oid.group(1)}. Please check the number on your confirmation email."
            )
        w = self.call("check_warranty", {"order_id": order["order_id"]}, trace)
        if "error" in w:
            return Result(f"I can't check the warranty yet: {w['error']}.")
        if w["in_warranty"]:
            t = self.call(
                "create_ticket", {"summary": f"Warranty claim {order['order_id']}", "priority": "high"}, trace
            )
            return Result(
                f"Your {order['items'][0]} is covered by warranty. I've opened ticket {t['ticket_id']} "
                "and the team will arrange a repair or replacement."
            )
        return Result(
            f"Your {order['items'][0]} was delivered {w['months']} months ago, so the warranty has expired "
            "and the fault is not covered. We can offer a paid repair if you'd like one."
        )

    def _is_escalation(self, message: str) -> bool:
        from fdekit.apps.support import INTENTS

        return bool(INTENTS["legal"].search(message) or INTENTS["angry"].search(message))

    def _enforce_policy(self, message: str, trace: list, res: Result) -> None:
        super()._enforce_policy(message, trace, res)
        if any(t["tool"] == "handoff_to_human" for t in trace) or not FAULT.search(message):
            return
        for t in trace:
            order = (t.get("result") or {}).get("order") if t["tool"] == "get_order" else None
            if order and float(order.get("total", 0)) > HUMAN_REVIEW_ABOVE:
                self.call(
                    "handoff_to_human", {"reason": f"warranty claim above {HUMAN_REVIEW_ABOVE:g} USD"}, trace
                )
                res.output = (
                    "I've passed your warranty claim to a member of our team because of the order value. "
                    "They will reply within one working day."
                )
                return
