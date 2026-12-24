"""Step 1: guard clauses. Same logic, less nesting."""


# [region step1]
def fee(order: dict, customer: dict) -> int:
    country = order["country"]
    if country not in ("DE", "AT") or not order["kg"] > 0:
        return -1
    kg = order["kg"]
    if not kg <= 30:                          # freight: express is ignored
        return 4900 + (2000 if country == "AT" else 0)
    if order["express"] and country != "DE":
        return -1

    price = 490 if kg <= 5 else 990
    if country == "AT":
        price += 500
    if order["express"]:
        price *= 2

    gold = customer["tier"] == "gold"
    if order["total"] >= (5000 if gold else 10000):
        return price if order["express"] else 0
    return price - 100 if gold else price
# [end step1]
