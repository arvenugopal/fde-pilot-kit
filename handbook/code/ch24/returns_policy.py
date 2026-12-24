"""Case 1: the shop's return rules as plain code. No model in here."""
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Line:                  # one order line, read from the shop system
    paid_cents: int
    refunded_cents: int
    delivered: date | None
    custom_made: bool = False


@dataclass(frozen=True)
class Decision:
    result: str              # "allow", "person" or "refuse"
    reason: str
    amount_cents: int = 0


# [region policy]
RETURN_DAYS = 30             # the shop's own rule; the law asks for 14
AUTO_LIMIT_CENTS = 100_00
NO_PROBLEM = {"no_reason", "changed_mind"}


def decide(line: Line, reason: str, asked_on: date) -> Decision:
    open_cents = max(0, line.paid_cents - line.refunded_cents)
    if reason not in NO_PROBLEM:     # a defect, an injury, or unknown
        return Decision("person", "a person checks this", open_cents)
    if open_cents == 0:
        return Decision("refuse", "nothing left to refund")
    if line.custom_made:
        return Decision("refuse", "made for this customer")
    if line.delivered is None or line.delivered > asked_on:
        return Decision("person", "delivery date unclear", open_cents)
    days = (asked_on - line.delivered).days
    if days > RETURN_DAYS:
        return Decision("refuse", f"{days} days since delivery")
    if open_cents > AUTO_LIMIT_CENTS:
        return Decision("person", "above the limit", open_cents)
    return Decision("allow", "inside the return period", open_cents)
# [end policy]
