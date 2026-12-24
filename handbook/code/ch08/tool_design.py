"""The same job as a bad tool and as good tools."""
from typing import Any

from agent_loop import Tool, ToolProblem

# [region bad]
BAD_TOOL = {
    "name": "orders",
    "description": "Handles orders.",
    "schema": {"type": "object", "properties": {
        "action": {"type": "string"},       # which actions exist?
        "data": {"type": "string"}}},       # which format?
}
# It returns all 62 columns of all orders, or the text "error 17".
# [end bad]

ORDERS: dict[str, dict[str, Any]] = {}


# [region search]
async def search_orders(customer_email: str, status: str = "open",
                        limit: int = 5) -> dict[str, Any]:
    if not 1 <= limit <= 20:
        raise ToolProblem("limit must be from 1 to 20.")
    found = [{"order_id": key, "item": o["item"], "status": o["status"]}
             for key, o in ORDERS.items()
             if o["email"] == customer_email.strip().lower()
             and (status == "all" or o["status"] == status)]
    answer: dict[str, Any] = {"orders": found[:limit], "total": len(found)}
    if len(found) > limit:
        answer["hint"] = "More orders exist. Ask the customer for the item."
    return answer


SEARCH_ORDERS = Tool(
    name="search_orders",
    description=(
        "Find the orders of one customer. Use it when the customer gives "
        "no order id. Returns id, item and status. "
        "For the delivery day of one order, use get_order."),
    schema={"type": "object", "required": ["customer_email"],
            "properties": {
                "customer_email": {"type": "string"},
                "status": {"type": "string",
                           "enum": ["open", "shipped", "cancelled", "all"]},
                "limit": {"type": "integer"}}},
    run=search_orders, read_only=True)
# [end search]


# [region cancel]
async def cancel_order(order_id: str) -> dict[str, Any]:
    order = ORDERS.get(order_id)
    if order is None:
        raise ToolProblem(f"No order '{order_id}'. Use search_orders.")
    if order["status"] == "shipped":
        raise ToolProblem(f"{order_id} is already shipped. "
                          "You cannot cancel it. Offer a return.")
    changed = order["status"] != "cancelled"
    order["status"] = "cancelled"           # a second call does no harm
    return {"order_id": order_id, "status": "cancelled",
            "changed_now": changed}
# [end cancel]
