"""A small MCP server. Run: python orders_server.py"""
# [region server]
from typing import Any

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("orders", instructions="Look up customer orders.")
ORDERS = {"A-1001": {"status": "shipped", "arrives": "2026-12-28"},
          "A-1002": {"status": "waiting for stock", "arrives": None}}


@mcp.tool()                              # the model may call it
def get_order(order_id: str) -> dict[str, Any]:
    """Status and arrival day of one order. order_id is like 'A-1001'."""
    if order_id not in ORDERS:
        raise ToolError(f"No order '{order_id}'. "
                        "An order id looks like 'A-1001'.")
    return ORDERS[order_id]


@mcp.resource("policy://returns")        # the host may read it
def returns_policy() -> str:
    """The returns policy."""
    return "Customers can return goods for 30 days."


@mcp.prompt()                            # the user may pick it
def draft_reply(order_id: str) -> str:
    """A short reply about one order."""
    return f"Write a short, polite reply about order {order_id}."


if __name__ == "__main__":
    mcp.run(transport="stdio")           # remote: "streamable-http"
# [end server]
