"""The ticket format. One place for labels, so every step agrees."""

from __future__ import annotations

import json

CATEGORIES = ["card_lost", "fraud", "loan", "access", "fee_dispute",
              "transfer"]
PRIORITIES = ["low", "medium", "high"]
PRODUCTS = ["credit_card", "debit_card", "savings", "current_account",
            "home_loan", "personal_loan", "mobile_app"]
FIELDS = {"category": CATEGORIES, "priority": PRIORITIES,
          "product": PRODUCTS}

CATEGORY_TITLES = {
    "card_lost": "Lost or stolen card", "fraud": "Possible fraud",
    "loan": "Loan question", "access": "Login problem",
    "fee_dispute": "Fee dispute", "transfer": "Transfer problem",
}
PRODUCT_TITLES = {
    "credit_card": "credit card", "debit_card": "debit card",
    "savings": "savings account", "current_account": "current account",
    "home_loan": "home loan", "personal_loan": "personal loan",
    "mobile_app": "mobile app",
}

SYSTEM_PROMPT = (
    "You turn a bank customer message into a support ticket. "
    "Reply with JSON only: category, priority, product, summary.")


def make_summary(category: str, product: str) -> str:
    """Our small model builds the summary from two fields.

    A real tuned LLM writes the summary itself. Then you grade it with
    a judge or a word-overlap score, not with exact match.
    """
    return f"{CATEGORY_TITLES[category]} on {PRODUCT_TITLES[product]}"


def make_ticket(category: str, priority: str, product: str) -> dict:
    return {"category": category, "priority": priority,
            "product": product,
            "summary": make_summary(category, product)}


# [region parse]
def parse_ticket(text: str) -> dict | None:
    """Strict parse. Anything that is not a valid ticket returns None."""
    try:
        data = json.loads(text)
    except (TypeError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    if set(data) != {"category", "priority", "product", "summary"}:
        return None
    for name, allowed in FIELDS.items():
        if data[name] not in allowed:
            return None
    summary = data["summary"]
    if not isinstance(summary, str) or not 0 < len(summary) <= 120:
        return None
    return data
# [end parse]
