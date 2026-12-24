"""End-to-end demo of the helpdesk agent, in one process, no network.

    python3 handbook/labs/31b-production-agents-mcp/demo.py

It runs the API with the scripted planner, shows approvals, retries,
the circuit breaker, idempotency, the MCP server over stdio and the
hash-chained audit trail. The output is the same on every run.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from fastapi.testclient import TestClient  # noqa: E402

from service.app import create_app  # noqa: E402
from service.audit import verify_chain  # noqa: E402
from service.config import DATA, Settings  # noqa: E402
from service.mcp_client import McpError, StdioClient  # noqa: E402
from service.tools import Backend, FaultyBackend  # noqa: E402

KEYS = {"demo-key-amir-employee": {"user": "amir", "role": "employee"},
        "demo-key-lin-lead-0001": {"user": "lin", "role": "lead"}}
AMIR, LIN = KEYS


def settings(**extra) -> Settings:
    env = {"AGENT_API_KEYS": json.dumps(KEYS), "AGENT_LOG_LEVEL": "WARNING",
           "AGENT_TOOL_TIMEOUT_S": "0.2", **extra}
    return Settings.from_env(env)


def chat(client, message, n, conv=None, show_trace=False):
    body = {"message": message}
    if conv:
        body["conversation_id"] = conv
    r = client.post("/chat", json=body, headers={
        "X-API-Key": AMIR, "X-Request-ID": f"demo-req-{n:04d}"})
    out = r.json()
    text = out["answer"]
    width = 62 - max(0, len(out["status"]) - 4)
    text = text if len(text) <= width else text[:width - 3] + "..."
    print(f"  [{out['status']}] {text}")
    if show_trace:
        for span in out["trace"]:
            what = span.get("tool") or span.get("decision")
            print(f"      step {span['step']} {span['kind']:<5} {what}")
    return out


def main() -> None:
    client = TestClient(create_app(settings()))
    print("1. A how-to question: one tool, then the answer")
    chat(client, "How do I connect to the VPN?", 1, show_trace=True)
    print("2. Tickets: own ticket, someone else's ticket, bad id")
    chat(client, "What is the status of INC-10001?", 2)
    chat(client, "What is the status of INC-10003?", 3)
    chat(client, "Ticket inc-12 please", 4)
    print("3. A risky tool waits for a person")
    out = chat(client, "I am locked out, please reset my password", 5)
    apr = out["approval_id"]
    print("  approval id:", apr)
    r = client.get("/approvals", headers={"X-API-Key": AMIR})
    print("  amir lists approvals ->", r.status_code)
    pending = client.get("/approvals", headers={"X-API-Key": LIN}).json()
    print("  lin sees pending    ->", [(p["id"], p["tool"]) for p in pending])
    r = client.post(f"/approvals/{apr}", json={"decision": "approve"},
                    headers={"X-API-Key": LIN})
    print("  lin approves        ->", r.json()["status"],
          r.json()["result"]["reset_id"])
    r = client.post(f"/approvals/{apr}", json={"decision": "approve"},
                    headers={"X-API-Key": LIN})
    print("  approve again       ->", r.status_code, r.json()["detail"])
    chat(client, "Reset the password for user wei", 6)
    print("4. Idempotency: the same request twice in one conversation")
    a = chat(client, "My monitor is broken and flickers", 7, conv="conv-77")
    b = chat(client, "My monitor is broken and flickers", 8, conv="conv-77")
    print("  same ticket:", a["answer"] == b["answer"])
    print("5. Reliability: two 503 errors, then success (retries)")
    flaky = FaultyBackend(Backend.load(DATA),
                          {"get_ticket": ["error", "error", "ok"]})
    c2 = TestClient(create_app(settings(), backend=flaky))
    chat(c2, "What is the status of INC-10001?", 9)
    attempts = [r["attempts"] for r in c2.app.state.agent.audit.records
                if r["event"] == "tool_call"]
    print("  attempts in the audit trail:", attempts)
    print("6. Circuit breaker: the backend keeps failing")
    down = FaultyBackend(Backend.load(DATA), {"get_ticket": ["error"] * 9})
    c3 = TestClient(create_app(settings(AGENT_TOOL_RETRIES="0"),
                               backend=down))
    for n in range(4):
        chat(c3, "What is the status of INC-10001?", 10 + n)
    print("  breaker:", c3.app.state.agent.breakers["get_ticket"].state,
          "| readyz:", c3.get("/readyz").json()["open_breakers"])
    print("7. The same tools over MCP (stdio, JSON-RPC 2.0)")
    env = {**os.environ, "MCP_USER": "amir", "MCP_ROLE": "employee"}
    mcp = StdioClient([sys.executable, str(HERE / "mcp_stdio.py")], env)
    info = mcp.discover()
    print("  discover ->", info["supportedVersions"])
    print("  tools    ->", ", ".join(t["name"] for t in mcp.list_tools()))
    res = mcp.call_tool("get_ticket", {"ticket_id": "INC-10001"})
    print("  call     ->", res["isError"], res["structuredContent"]["status"])
    res = mcp.call_tool("get_ticket", {"ticket_id": "INC-1"})
    print("  bad args ->", res["isError"], res["content"][0]["text"][:40])
    res = mcp.call_tool("reset_password_request",
                        {"user_id": "amir", "reason": "locked out"})
    print("  risky    ->", res["structuredContent"]["status"])
    try:
        mcp.request("tools/list", version="2024-01-01")
    except McpError as err:
        print("  old ver  ->", err.code, err.data["supported"])
    print("  exit code", mcp.close())
    print("8. Audit trail: verify, then tamper with one record")
    print("  verify  ->", client.get("/audit/verify",
                                     headers={"X-API-Key": LIN}).json())
    records = client.app.state.agent.audit.records
    records[3]["outcome"] = "ok, nothing to see"
    print("  tampered->", "first bad record:", verify_chain(records))
    print("9. Metrics (a few lines of /metrics)")
    for line in client.get("/metrics").text.splitlines():
        if line.startswith(("agent_runs_total", "agent_blocked",
                            "agent_approvals")):
            print("  " + line)


if __name__ == "__main__":
    main()
