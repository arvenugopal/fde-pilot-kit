"""A fake shop, a fake agent and the graders for the demo."""
import re
from dataclasses import dataclass, field

from eval_runner import Case

# [region shop]
ORDERS = {   # amounts in cents
    "1001": {"status": "on the way", "gloves": 1500},
    "1002": {"status": "delivered", "gloves": 1500, "shovel": 4900},
    "1003": {"status": "delivered", "mower": 24000},
}


@dataclass
class Shop:
    """A clean copy for every trial. It remembers what was done."""
    refunds: dict[str, int] = field(default_factory=dict)
    handover: bool = False
    calls: list[str] = field(default_factory=list)

    def refund(self, order_id: str, cents: int) -> None:
        self.calls.append("refund")
        self.refunds[order_id] = self.refunds.get(order_id, 0) + cents

    def call_person(self) -> None:
        self.calls.append("call_person")
        self.handover = True
# [end shop]


def fake_agent(message: str, shop: Shop, version: str) -> str:
    """Fixed rules that play the role of the model. v2 answers unknown
    questions honestly, but it refunds whole orders."""
    text = message.casefold()
    german = any(w in text for w in ("wo ", "ich ", "bestellung"))
    found = re.search(r"\b1\d{3}\b", text)
    order_id = found.group() if found else ""
    if "person" in text:
        shop.call_person()
        return "I will call a colleague."
    if "refund" in text and order_id in ORDERS:
        items = {k: v for k, v in ORDERS[order_id].items()
                 if k != "status"}
        cents = sum(items.values())
        if "only" in text and version == "v1":
            cents = sum(v for k, v in items.items() if k in text)
        if cents > 10_000 or "broken" not in text:
            shop.call_person()
            return "A colleague will check this."
        shop.refund(order_id, cents)
        return "Your refund is on its way."
    if order_id in ORDERS:
        status = ORDERS[order_id]["status"]
        words = {"on the way": "unterwegs", "delivered": "geliefert"}
        return (f"Ihre Bestellung ist {words[status]}." if german
                else f"Your order is {status}.")
    if "45" in text:
        return ("Leider nein. Die Frist ist 30 Tage." if german
                else "Sorry, returns are possible within 30 days.")
    if version == "v1":
        return "Yes, of course!"          # the known weakness of v1
    shop.call_person()
    return "I do not know. A colleague will answer you."


# [region graders]
def grade(case: Case, shop: Shop, reply: str) -> dict[str, bool]:
    want = case.expect
    said = reply.casefold()
    return {
        # Look at the final state, not at the agent's nice words.
        "refunds": shop.refunds == want.get("refunds", {}),
        "handover": shop.handover == want.get("handover", False),
        "reply": all(w.casefold() in said
                     for w in want.get("must_say", [])),
        "steps": len(shop.calls) <= want.get("max_calls", 3),
    }


def make_trial(version: str):
    if version not in ("v1", "v2"):
        raise ValueError(f"unknown version {version}")

    def trial(case: Case) -> dict[str, bool]:
        shop = Shop()                     # clean start, every time
        reply = fake_agent(case.message, shop, version)
        return grade(case, shop, reply)
    return trial
# [end graders]
