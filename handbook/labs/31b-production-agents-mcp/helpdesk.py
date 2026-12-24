"""A small command line to look inside the helpdesk agent, step by step.

    python3 handbook/labs/31b-production-agents-mcp/helpdesk.py tools
    python3 handbook/labs/31b-production-agents-mcp/helpdesk.py check \
        get_ticket '{"ticket_id": "INC-1"}'
    python3 handbook/labs/31b-production-agents-mcp/helpdesk.py run \
        "How do I connect to the VPN?" --user amir --role employee
    python3 handbook/labs/31b-production-agents-mcp/helpdesk.py faults \
        error,error,ok
    python3 handbook/labs/31b-production-agents-mcp/helpdesk.py mcp \
        handbook/labs/31b-production-agents-mcp/data/mcp_session.jsonl

Options: --max-steps N --max-tokens N for the budget lessons.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from service.agent import Agent, Limits  # noqa: E402
from service.audit import AuditTrail  # noqa: E402
from service.config import DATA  # noqa: E402
from service.planner import ScriptedPlanner  # noqa: E402
from service.policy import ApprovalStore  # noqa: E402
from service.tools import (REGISTRY, Backend, Context,  # noqa: E402
                           FaultyBackend, validate)


def show(result) -> None:
    for span in result.trace:
        what = span.get("tool") or span.get("decision")
        flag = " error" if span.get("error") else ""
        flag += " pending" if span.get("pending") else ""
        print(f"  step {span['step']} {span['kind']:<5} {what}{flag}")
    print(f"status={result.status} steps={result.steps} "
          f"tool_calls={result.tool_calls} tokens~{result.tokens}")
    print(textwrap.fill("answer: " + result.answer, 76,
                        subsequent_indent="        "))


def mcp(session: Path, user: str, role: str) -> None:
    """Send every line of a session file to the stdio server, then print
    one short line per reply."""
    env = {**os.environ, "MCP_USER": user, "MCP_ROLE": role}
    run = subprocess.run([sys.executable, str(HERE / "mcp_stdio.py")],
                         input=session.read_text(), capture_output=True,
                         text=True, env=env, timeout=20)
    sent = len([x for x in session.read_text().splitlines() if x.strip()])
    replies = [json.loads(x) for x in run.stdout.splitlines()]
    print(f"sent {sent} lines, got {len(replies)} replies, "
          f"exit code {run.returncode}")
    for r in replies:
        if "error" in r:
            e = r["error"]
            print(f"  id={r['id']} error {e['code']}: {e['message'][:44]}")
            continue
        res = r["result"]
        if "tools" in res:
            info = "tools: " + ", ".join(t["name"] for t in res["tools"])
        elif "supportedVersions" in res:
            info = "versions: " + ", ".join(res["supportedVersions"])
        else:
            data = res.get("structuredContent", {})
            text = (f"status={data['status']}" if "status" in data
                    else res["content"][0]["text"][:40])
            info = f"isError={res['isError']} {text}"
        print("  " + textwrap.shorten(f"id={r['id']} {info}", 74,
                                      placeholder=" ..."))


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["tools", "check", "run", "faults", "mcp"])
    ap.add_argument("text", nargs="*")
    ap.add_argument("--user", default="amir")
    ap.add_argument("--role", default="employee")
    ap.add_argument("--max-steps", type=int, default=6)
    ap.add_argument("--max-tokens", type=int, default=6000)
    args = ap.parse_args(argv)
    backend = Backend.load(DATA)
    if args.command == "tools":
        for spec in REGISTRY.values():
            fields = ", ".join(spec.schema["required"])
            kind = "risky write" if spec.risky else (
                "write" if spec.writes else "read")
            print(f"{spec.name:<23} {kind:<12} needs: {fields}")
        return
    if args.command == "check":
        problems = validate(REGISTRY[args.text[0]].schema,
                            json.loads(args.text[1]))
        print("ok" if not problems else "\n".join(problems))
        return
    if args.command == "mcp":
        mcp(Path(args.text[0]), args.user, args.role)
        return
    if args.command == "faults":
        backend = FaultyBackend(backend, {"get_ticket":
                                          args.text[0].split(",")})
        args.text = ["What is the status of INC-10001?"]
    agent = Agent(ScriptedPlanner(), backend, ApprovalStore(3600),
                  AuditTrail(), Limits(max_steps=args.max_steps,
                                       max_tokens=args.max_tokens),
                  tool_timeout_s=0.2)
    result = agent.run(" ".join(args.text),
                       Context(args.user, args.role, "cli"))
    show(result)
    for rec in agent.audit.records:
        if rec["event"] == "tool_call":
            print(f"audit: {rec['tool']} outcome={rec['outcome']} "
                  f"attempts={rec['attempts']}")


if __name__ == "__main__":
    main()
