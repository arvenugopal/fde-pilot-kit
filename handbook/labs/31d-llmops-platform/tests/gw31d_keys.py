"""Demo keys for the tests (invented, lab only, not secrets)."""

KEYS = {"payments": "gw-payments-demo", "hr-bot": "gw-hrbot-demo",
        "search": "gw-search-demo", "admin": "gw-admin-demo"}


def auth(who: str) -> dict:
    return {"Authorization": f"Bearer {KEYS[who]}"}
