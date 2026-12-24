"""Production agents track: the six exercises, solved.

Run:  python3 handbook/labs/31b-production-agents-mcp/exercises/solution.py
Test: LAB=solution python3 -m pytest handbook/labs/31b-production-agents-mcp
"""

from __future__ import annotations

import hashlib
import json
import random
import re

GENESIS = "0" * 64


# Lab 1 ------------------------------------------------------------------
def validate_args(schema: dict, args: dict) -> list[str]:
    """Check required fields, unknown fields, type string, enum, pattern.
    Return a list of problems (empty: the arguments are fine)."""
    props = schema.get("properties", {})
    errors = [f"missing {n}" for n in schema.get("required", [])
              if n not in args]
    errors += [f"unknown {n}" for n in args if n not in props]
    for name, value in args.items():
        rule = props.get(name)
        if rule is None:
            continue
        if rule.get("type") == "string" and not isinstance(value, str):
            errors.append(f"{name} must be a string")
            continue
        if "enum" in rule and value not in rule["enum"]:
            errors.append(f"{name} must be one of {rule['enum']}")
        if "pattern" in rule and not re.fullmatch(rule["pattern"], value):
            errors.append(f"{name} has the wrong format")
    return errors


# Lab 2 ------------------------------------------------------------------
def stop_reason(steps: int, calls: int, tokens: int, seconds: float,
                limits: dict) -> str | None:
    """Return the first limit that is passed, in this order: steps,
    tool_calls, tokens, seconds. None means: keep going."""
    for name, value in (("steps", steps), ("tool_calls", calls),
                        ("tokens", tokens), ("seconds", seconds)):
        if value > limits[name]:
            return name
    return None


# Lab 3 ------------------------------------------------------------------
def decide(role: str, tool: str, risky: bool, policy: dict) -> str:
    """'deny' if the role may not use the tool, 'approve' if the tool is
    risky (a person must say yes), else 'allow'."""
    if tool not in policy.get(role, set()):
        return "deny"
    return "approve" if risky else "allow"


# Lab 4 ------------------------------------------------------------------
def backoff_delays(retries: int, base: float, cap: float,
                   seed: int) -> list[float]:
    """Full jitter: wait n is random between 0 and min(cap, base * 2**n).
    Use random.Random(seed) so the result is the same on every run."""
    rng = random.Random(seed)
    return [rng.uniform(0, min(cap, base * 2 ** n)) for n in range(retries)]


# Lab 5 ------------------------------------------------------------------
def handle_request(msg: dict, tools: dict) -> dict | None:
    """A tiny JSON-RPC 2.0 dispatcher with tools/list and tools/call.
    tools maps a name to a function(arguments) -> str."""
    if msg.get("jsonrpc") != "2.0" or "method" not in msg:
        return {"jsonrpc": "2.0", "id": None,
                "error": {"code": -32600, "message": "Invalid Request"}}
    if "id" not in msg:
        return None                          # a notification
    msg_id, method = msg["id"], msg["method"]
    params = msg.get("params", {})
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id,
                "result": {"tools": [{"name": n} for n in sorted(tools)]}}
    if method == "tools/call":
        name = params.get("name")
        if name not in tools:
            return {"jsonrpc": "2.0", "id": msg_id, "error": {
                "code": -32602, "message": f"Unknown tool: {name}"}}
        text = tools[name](params.get("arguments", {}))
        return {"jsonrpc": "2.0", "id": msg_id, "result": {
            "content": [{"type": "text", "text": text}],
            "isError": False}}
    return {"jsonrpc": "2.0", "id": msg_id,
            "error": {"code": -32601, "message": "Method not found"}}


# Lab 6 ------------------------------------------------------------------
def entry_hash(prev: str, body: dict) -> str:
    raw = prev + json.dumps(body, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def add_record(chain: list[dict], body: dict) -> None:
    prev = chain[-1]["hash"] if chain else GENESIS
    chain.append({"body": body, "prev": prev,
                  "hash": entry_hash(prev, body)})


def verify_chain(chain: list[dict]) -> int:
    """Return -1 if intact, else the index of the first broken record."""
    prev = GENESIS
    for i, rec in enumerate(chain):
        if rec["prev"] != prev or rec["hash"] != entry_hash(prev,
                                                           rec["body"]):
            return i
        prev = rec["hash"]
    return -1


if __name__ == "__main__":
    schema = {"required": ["ticket_id"], "properties": {
        "ticket_id": {"type": "string", "pattern": r"INC-\d{5}"}}}
    print("1 validate :", validate_args(schema, {"ticket_id": "INC-1",
                                                 "x": 1}))
    limits = {"steps": 6, "tool_calls": 8, "tokens": 6000, "seconds": 30}
    print("2 stop     :", stop_reason(3, 9, 100, 1.0, limits),
          stop_reason(3, 2, 100, 1.0, limits))
    policy = {"employee": {"search_kb", "reset_password_request"}}
    print("3 decide   :", decide("employee", "search_kb", False, policy),
          decide("employee", "reset_password_request", True, policy),
          decide("guest", "search_kb", False, policy))
    print("4 backoff  :", [round(d, 3) for d in backoff_delays(3, 0.1, 1.0,
                                                               7)])
    reply = handle_request({"jsonrpc": "2.0", "id": 1, "method":
                            "tools/call", "params": {"name": "echo",
                            "arguments": {"t": "hi"}}},
                           {"echo": lambda a: a["t"]})
    print("5 jsonrpc  :", reply["result"]["content"][0]["text"])
    chain: list[dict] = []
    for n in range(3):
        add_record(chain, {"n": n})
    chain[1]["body"]["n"] = 99
    print("6 chain    :", verify_chain(chain))
