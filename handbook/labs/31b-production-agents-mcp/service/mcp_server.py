"""Lab 5: a minimal MCP-style server over stdio (JSON-RPC 2.0, stdlib).

A teaching implementation of a small part of MCP revision 2026-07-28:
server/discover, tools/list and tools/call, plus the legacy initialize
handshake for older clients. Use an official SDK in production.
"""

from __future__ import annotations

import json
import logging
import os
import sys
from pathlib import Path

PROTOCOL = "2026-07-28"
LEGACY = "2025-11-25"
SUPPORTED = [PROTOCOL, LEGACY]
SERVER_INFO = {"name": "tanjong-helpdesk", "version": "1.0.0"}
META = "io.modelcontextprotocol/"

PARSE_ERROR, INVALID_REQUEST = -32700, -32600
METHOD_NOT_FOUND, INVALID_PARAMS = -32601, -32602
UNSUPPORTED_VERSION = -32022


def error(msg_id, code: int, message: str, data=None) -> dict:
    err = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {"jsonrpc": "2.0", "id": msg_id, "error": err}


def ok(msg_id, result: dict) -> dict:
    result = {"resultType": "complete", **result}
    result.setdefault("_meta", {})[META + "serverInfo"] = SERVER_INFO
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


# [region dispatch]
class McpServer:
    def __init__(self, agent, ctx) -> None:
        self.agent, self.ctx = agent, ctx    # ctx: who runs the server
        self.legacy = False                  # set by initialize

    def handle_line(self, line: str) -> dict | None:
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            return error(None, PARSE_ERROR, "Parse error")
        return self.handle(msg)

    def handle(self, msg) -> dict | None:
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" \
                or not isinstance(msg.get("method"), str):
            return error(None, INVALID_REQUEST, "Invalid Request")
        method, params = msg["method"], msg.get("params") or {}
        if "id" not in msg:                  # a notification: no reply
            return None
        msg_id = msg["id"]
        if method == "initialize":           # legacy clients only
            self.legacy = True
            return {"jsonrpc": "2.0", "id": msg_id, "result": {
                "protocolVersion": LEGACY,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO}}
        if not self.legacy:                  # modern: version per request
            version = params.get("_meta", {}).get(META + "protocolVersion")
            if version is None:
                return error(msg_id, INVALID_PARAMS,
                             "missing _meta " + META + "protocolVersion")
            if version not in SUPPORTED:
                return error(msg_id, UNSUPPORTED_VERSION,
                             "Unsupported protocol version",
                             {"supported": SUPPORTED,
                              "requested": version})
        if method == "server/discover":
            return ok(msg_id, {
                "supportedVersions": SUPPORTED,
                "capabilities": {"tools": {}},
                "instructions": "IT helpdesk tools for Tanjong Data.",
                "ttlMs": 3600000, "cacheScope": "public"})
        if method == "tools/list":
            return ok(msg_id, {"tools": self.agent.tools,
                               "ttlMs": 300000, "cacheScope": "private"})
        if method == "tools/call":
            return self.call_tool(msg_id, params)
        return error(msg_id, METHOD_NOT_FOUND, f"Method not found: {method}")

    def call_tool(self, msg_id, params: dict) -> dict:
        name, args = params.get("name"), params.get("arguments", {})
        if name not in {t["name"] for t in self.agent.tools}:
            return error(msg_id, INVALID_PARAMS, f"Unknown tool: {name}")
        # The same guards as the HTTP agent: schema, role, approval.
        out = self.agent.execute(name, args, self.ctx)
        content = out["content"]
        text = content if isinstance(content, str) else json.dumps(
            content, sort_keys=True)
        result = {"content": [{"type": "text", "text": text}],
                  "isError": out["is_error"]}
        if isinstance(content, dict):
            result["structuredContent"] = content
        return ok(msg_id, result)
# [end dispatch]


def build_from_env():
    """Credentials for stdio come from the environment, not from OAuth."""
    from .agent import Agent, Limits
    from .audit import AuditTrail
    from .config import DATA
    from .policy import ApprovalStore
    from .planner import ScriptedPlanner
    from .tools import Backend, Context

    data = Path(os.environ.get("AGENT_DATA_DIR", str(DATA)))
    agent = Agent(ScriptedPlanner(), Backend.load(data),
                  ApprovalStore(3600), AuditTrail(
                      os.environ.get("AGENT_AUDIT_PATH", "")), Limits())
    ctx = Context(os.environ.get("MCP_USER", "guest"),
                  os.environ.get("MCP_ROLE", "guest"), "mcp-stdio")
    return McpServer(agent, ctx)


# [region stdio]
def serve_stdio(server: McpServer, stdin=sys.stdin,
                stdout=sys.stdout) -> None:
    """One JSON message per line. Only MCP messages go to stdout; logs go
    to stderr. End of input means: shut down."""
    log = logging.getLogger("mcp")
    for line in stdin:
        if not line.strip():
            continue
        reply = server.handle_line(line)
        if reply is not None:
            stdout.write(json.dumps(reply, separators=(",", ":")) + "\n")
            stdout.flush()
    log.info("stdin closed, exiting")
# [end stdio]
