"""Lab 5: the minimal MCP-style server and client."""

import json
import os
import sys
from pathlib import Path

import pytest
from agent_service.agent import Agent, Limits
from agent_service.audit import AuditTrail
from agent_service.config import DATA
from agent_service.mcp_client import McpError, StdioClient
from agent_service.mcp_server import META, PROTOCOL, McpServer
from agent_service.planner import ScriptedPlanner
from agent_service.policy import ApprovalStore
from agent_service.tools import Backend, Context

TRACK = Path(__file__).resolve().parents[1]
def modern():
    return {"_meta": {META + "protocolVersion": PROTOCOL}}


def server(role="employee"):
    agent = Agent(ScriptedPlanner(), Backend.load(DATA), ApprovalStore(60),
                  AuditTrail(), Limits())
    return McpServer(agent, Context("amir", role, "mcp"))


def req(method, params=None, msg_id=1):
    return {"jsonrpc": "2.0", "id": msg_id, "method": method,
            "params": {**modern(), **(params or {})}}


def test_jsonrpc_errors():
    s = server()
    assert s.handle_line("{nope")["error"]["code"] == -32700
    assert s.handle({"id": 1, "method": "x"})["error"]["code"] == -32600
    assert s.handle(req("files/delete"))["error"]["code"] == -32601
    note = {"jsonrpc": "2.0", "method": "notifications/cancelled"}
    assert s.handle(note) is None                  # never answered
    bare = {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}
    assert s.handle(bare)["error"]["code"] == -32602
    old = req("tools/list")
    old["params"]["_meta"][META + "protocolVersion"] = "1900-01-01"
    err = s.handle(old)["error"]
    assert err["code"] == -32022 and PROTOCOL in err["data"]["supported"]


def test_discover_and_list():
    s = server()
    d = s.handle(req("server/discover"))["result"]
    assert d["resultType"] == "complete" and PROTOCOL in \
        d["supportedVersions"]
    assert d["_meta"][META + "serverInfo"]["name"] == "tanjong-helpdesk"
    assert {"ttlMs", "cacheScope", "capabilities"} <= set(d)
    tools = s.handle(req("tools/list"))["result"]["tools"]
    names = [t["name"] for t in tools]
    assert names == sorted(names)                  # stable order
    assert all("inputSchema" in t for t in tools)


def test_tools_call_results():
    s = server()
    ok = s.handle(req("tools/call", {"name": "get_ticket", "arguments":
                                     {"ticket_id": "INC-10001"}}))["result"]
    assert ok["isError"] is False
    assert ok["structuredContent"]["status"] == "in progress"
    assert json.loads(ok["content"][0]["text"])["id"] == "INC-10001"
    bad = s.handle(req("tools/call", {"name": "get_ticket", "arguments":
                                      {"ticket_id": "x"}}))["result"]
    assert bad["isError"] is True and "wrong format" in \
        bad["content"][0]["text"]
    unknown = s.handle(req("tools/call", {"name": "rm_rf", "arguments": {}}))
    assert unknown["error"]["code"] == -32602
    denied = server("guest").handle(req("tools/call", {
        "name": "create_ticket", "arguments": {
            "summary": "Door broken", "priority": "low",
            "category": "other"}}))["result"]
    assert denied["isError"] and "permission denied" in \
        denied["content"][0]["text"]


def test_legacy_initialize():
    s = server()
    init = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-11-25", "capabilities": {},
        "clientInfo": {"name": "old", "version": "0"}}}
    assert s.handle(init)["result"]["protocolVersion"] == "2025-11-25"
    bare = {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}
    assert "result" in s.handle(bare)


def test_stdio_round_trip():
    env = {**os.environ, "MCP_USER": "amir", "MCP_ROLE": "employee"}
    client = StdioClient([sys.executable, str(TRACK / "mcp_stdio.py")], env)
    try:
        assert client.discover()["resultType"] == "complete"
        assert len(client.list_tools()) == 4
        r = client.call_tool("search_kb", {"query": "printer"})
        assert r["structuredContent"]["results"][0]["id"] == "KB-002"
        with pytest.raises(McpError) as err:
            client.request("tools/list", version="2020-01-01")
        assert err.value.code == -32022
    finally:
        assert client.close() == 0
