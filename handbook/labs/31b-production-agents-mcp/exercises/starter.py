"""Production agents track: six exercises. Fill in each TODO.

Test: python3 -m pytest handbook/labs/31b-production-agents-mcp/exercises
The tests fail with NotImplementedError until you finish a TODO.
"""

from __future__ import annotations

import hashlib
import json
import random  # noqa: F401  (you will need it)
import re  # noqa: F401

GENESIS = "0" * 64


# Lab 1 ------------------------------------------------------------------
def validate_args(schema: dict, args: dict) -> list[str]:
    """Check required fields, unknown fields, type string, enum, pattern.
    Return a list of problems (empty: the arguments are fine)."""
    # TODO: required fields first, then unknown fields, then for each
    # value: type string, enum, re.fullmatch(pattern, value)
    raise NotImplementedError("Lab 1: validate the arguments")


# Lab 2 ------------------------------------------------------------------
def stop_reason(steps: int, calls: int, tokens: int, seconds: float,
                limits: dict) -> str | None:
    """Return the first limit that is passed, in this order: steps,
    tool_calls, tokens, seconds. None means: keep going."""
    # TODO: compare each value with limits[name] in the given order
    raise NotImplementedError("Lab 2: stop conditions")


# Lab 3 ------------------------------------------------------------------
def decide(role: str, tool: str, risky: bool, policy: dict) -> str:
    """'deny' if the role may not use the tool, 'approve' if the tool is
    risky (a person must say yes), else 'allow'."""
    # TODO: deny if the tool is not in policy[role], then risky
    raise NotImplementedError("Lab 3: allow, approve or deny")


# Lab 4 ------------------------------------------------------------------
def backoff_delays(retries: int, base: float, cap: float,
                   seed: int) -> list[float]:
    """Full jitter: wait n is random between 0 and min(cap, base * 2**n).
    Use random.Random(seed) so the result is the same on every run."""
    # TODO: rng = random.Random(seed), then one rng.uniform per retry
    raise NotImplementedError("Lab 4: backoff with full jitter")


# Lab 5 ------------------------------------------------------------------
def handle_request(msg: dict, tools: dict) -> dict | None:
    """A tiny JSON-RPC 2.0 dispatcher with tools/list and tools/call.
    tools maps a name to a function(arguments) -> str."""
    # TODO: invalid request, notification (no id), tools/list,
    # tools/call (unknown tool: -32602), else -32601
    raise NotImplementedError("Lab 5: JSON-RPC dispatcher")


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
    # TODO: walk the chain, recompute entry_hash(prev, body), compare
    # with rec["hash"] and rec["prev"]
    raise NotImplementedError("Lab 6: verify the hash chain")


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
