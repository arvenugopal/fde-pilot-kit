"""The host side: use the tools of an MCP server in our agent loop."""
import asyncio
import sys
from pathlib import Path
from typing import Any

from mcp import Client, StdioServerParameters

from agent_loop import Limits, Tool, ToolProblem, run_agent
from scripted_model import ScriptedModel
from shop_demo import SCRIPT, show


# [region bridge]
async def tools_of(client: Client, allowed: dict[str, bool]) -> list[Tool]:
    """allowed: tool name -> is it read only? We decide, not the server."""
    def make(name: str) -> Any:
        async def run(**args: Any) -> Any:
            result = await client.call_tool(name, args)
            if result.is_error:
                raise ToolProblem(" ".join(
                    part.text for part in result.content
                    if part.type == "text"))
            return result.structured_content
        return run

    listed = await client.list_tools()      # only the first page
    return [Tool(t.name, t.description or "", t.input_schema,
                 make(t.name), read_only=allowed[t.name],
                 check_here=False)          # the server checks them
            for t in listed.tools if t.name in allowed]
# [end bridge]


# [region host]
async def host() -> str:
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("orders_server.py"))])
    async with Client(server) as client:
        tools = await tools_of(client, {"get_order": True})
        run = await run_agent(ScriptedModel(*SCRIPT), tools,
                              "Where are my orders A-1001 and 1002?",
                              Limits(seconds=20))
        return f"protocol: {client.protocol_version}\n{show(run)}"
# [end host]


if __name__ == "__main__":
    print(asyncio.run(host()))
