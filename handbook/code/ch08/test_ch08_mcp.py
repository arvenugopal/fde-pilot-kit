import asyncio
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

pytest.importorskip("mcp")
from mcp import Client  # noqa: E402

import orders_server  # noqa: E402
from mcp_bridge import host, tools_of  # noqa: E402

HERE = Path(__file__).parent


async def use(target):
    async with Client(target) as c:
        tools = await c.list_tools()
        good = await c.call_tool("get_order", {"order_id": "A-1001"})
        bad = await c.call_tool("get_order", {"order_id": "1002"})
        policy = await c.read_resource("policy://returns")
        prompt = await c.get_prompt("draft_reply", {"order_id": "A-1001"})
        assert c.protocol_version == "2026-07-28"
        assert [t.name for t in tools.tools] == ["get_order"]
        assert good.structured_content["status"] == "shipped"
        assert bad.is_error and "looks like 'A-1001'" in bad.content[0].text
        assert "30 days" in policy.contents[0].text
        assert "A-1001" in prompt.messages[0].content.text


def test_stdio_and_saved_output():
    assert asyncio.run(host()) == (
        HERE / "out_mcp.txt").read_text().strip()


def test_in_memory():
    asyncio.run(use(orders_server.mcp))


def test_streamable_http():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    code = ("from orders_server import mcp; "
            f"mcp.run(transport='streamable-http', port={port})")
    server = subprocess.Popen([sys.executable, "-c", code], cwd=HERE,
                              stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), 0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        asyncio.run(use(f"http://127.0.0.1:{port}/mcp"))
    finally:
        server.terminate()
        server.wait(10)


def test_only_allowed_tools_reach_the_loop():
    async def names(allowed):
        async with Client(orders_server.mcp) as c:
            return [t.name for t in await tools_of(c, allowed)]
    assert asyncio.run(names({})) == []
    assert asyncio.run(names({"get_order": False})) == ["get_order"]


def test_a_tool_with_optional_and_list_arguments():
    from typing import Any

    from mcp.server import MCPServer

    from agent_loop import Limits, ToolCall, run_tool
    server = MCPServer("search")

    @server.tool()
    def search(email: str, limit: int | None = None,
               tags: list[str] | None = None) -> dict[str, Any]:
        """Search."""
        return {"limit": limit, "tags": tags}

    async def call(args):
        async with Client(server) as client:
            [tool] = await tools_of(client, {"search": True})
            return await run_tool({"search": tool},
                                  ToolCall("1", "search", args),
                                  Limits(), [])
    good = asyncio.run(call({"email": "a@b.de", "limit": 3, "tags": ["x"]}))
    assert good["text"] == '{"limit": 3, "tags": ["x"]}'
    bad = asyncio.run(call({"limit": 3}))
    assert bad["is_error"] and "email" in bad["text"]
    assert "failed inside" not in bad["text"]
