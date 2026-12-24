"""Run the loop on a small invented shop and print the trace."""
import asyncio
import textwrap
from typing import Any

from agent_loop import Reply, Run, Tool, ToolCall, ToolProblem, run_agent
from scripted_model import ScriptedModel

# [region tool]
ORDERS = {"A-1001": {"status": "shipped", "arrives": "2026-12-28"},
          "A-1002": {"status": "waiting for stock", "arrives": None}}


async def get_order(order_id: str) -> dict[str, Any]:
    if order_id not in ORDERS:
        raise ToolProblem(f"No order '{order_id}'. "
                          "An order id looks like 'A-1001'.")
    return ORDERS[order_id]


GET_ORDER = Tool(
    name="get_order",
    description="Status and arrival day of one order. Read only.",
    schema={"type": "object", "required": ["order_id"],
            "properties": {"order_id": {"type": "string"}}},
    run=get_order, read_only=True, timeout_s=2.0)
# [end tool]


# [region script]
def call(call_id: str, order_id: str) -> ToolCall:
    return ToolCall(call_id, "get_order", {"order_id": order_id})


SCRIPT = (
    # Step 1: two reads at once. The second id has a wrong format.
    Reply(calls=(call("c1", "A-1001"), call("c2", "1002")), cost=0.004),
    # Step 2: the model read the error text and repairs its call.
    Reply(calls=(call("c3", "A-1002"),), cost=0.005),
    # Step 3: it has all facts and answers.
    Reply("A-1001 arrives on 28 December. A-1002 waits for stock.",
          cost=0.006),
)
# [end script]


def show(run: Run) -> str:
    lines = []
    for t in run.trace:
        if t["kind"] == "model":
            what = f"tool calls: {t['calls']}" if t["calls"] else "answer"
            lines.append(f"model  step {t['step']}: {what}")
        else:
            ok = "ok   " if t["ok"] else "ERROR"
            note = "" if t["ok"] else "\n" + textwrap.fill(
                t["note"], 74, initial_indent=" " * 9,
                subsequent_indent=" " * 9)
            lines.append(f"  tool {ok} {t['name']} {t['args']}{note}")
    lines.append(f"status: {run.status}, cost: ${run.cost:.3f}")
    lines.append(f"answer: {run.text}")
    return "\n".join(lines)


if __name__ == "__main__":
    result = asyncio.run(run_agent(
        ScriptedModel(*SCRIPT), [GET_ORDER],
        "Where are my orders A-1001 and 1002?"))
    print(show(result))
