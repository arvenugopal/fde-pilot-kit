"""Tests for the six exercises. Starter by default, LAB=solution for the
worked answer."""

SCHEMA = {"required": ["ticket_id", "priority"], "properties": {
    "ticket_id": {"type": "string", "pattern": r"INC-\d{5}"},
    "priority": {"type": "string", "enum": ["low", "high"]}}}
LIMITS = {"steps": 6, "tool_calls": 8, "tokens": 6000, "seconds": 30}


def test_lab1_validate(lab):
    assert lab.validate_args(SCHEMA, {"ticket_id": "INC-10001",
                                      "priority": "low"}) == []
    errs = lab.validate_args(SCHEMA, {"ticket_id": "INC-1", "x": 1})
    assert "missing priority" in errs and "unknown x" in errs
    assert "ticket_id has the wrong format" in errs
    assert lab.validate_args(SCHEMA, {"ticket_id": 5, "priority": "mid"}) \
        == ["ticket_id must be a string", "priority must be one of "
            "['low', 'high']"]


def test_lab2_stop(lab):
    assert lab.stop_reason(1, 1, 10, 0.1, LIMITS) is None
    assert lab.stop_reason(7, 9, 10, 0.1, LIMITS) == "steps"
    assert lab.stop_reason(6, 9, 10, 0.1, LIMITS) == "tool_calls"
    assert lab.stop_reason(6, 8, 6001, 31, LIMITS) == "tokens"
    assert lab.stop_reason(6, 8, 6000, 31, LIMITS) == "seconds"


def test_lab3_decide(lab):
    policy = {"employee": {"search_kb", "reset"}, "guest": {"search_kb"}}
    assert lab.decide("employee", "search_kb", False, policy) == "allow"
    assert lab.decide("employee", "reset", True, policy) == "approve"
    assert lab.decide("guest", "reset", True, policy) == "deny"
    assert lab.decide("nobody", "search_kb", False, policy) == "deny"


def test_lab4_backoff(lab):
    a = lab.backoff_delays(5, 0.1, 0.5, seed=3)
    assert a == lab.backoff_delays(5, 0.1, 0.5, seed=3)
    assert len(a) == 5
    assert all(0 <= d <= min(0.5, 0.1 * 2 ** i) for i, d in enumerate(a))
    assert a != lab.backoff_delays(5, 0.1, 0.5, seed=4)


def test_lab5_jsonrpc(lab):
    tools = {"echo": lambda args: args["text"]}
    call = {"jsonrpc": "2.0", "id": 7, "method": "tools/call",
            "params": {"name": "echo", "arguments": {"text": "hi"}}}
    reply = lab.handle_request(call, tools)
    assert reply["id"] == 7 and reply["result"]["content"][0]["text"] == "hi"
    listed = lab.handle_request({"jsonrpc": "2.0", "id": 1,
                                 "method": "tools/list"}, tools)
    assert listed["result"]["tools"] == [{"name": "echo"}]
    unknown = dict(call, params={"name": "rm", "arguments": {}})
    assert lab.handle_request(unknown, tools)["error"]["code"] == -32602
    other = {"jsonrpc": "2.0", "id": 2, "method": "x/y"}
    assert lab.handle_request(other, tools)["error"]["code"] == -32601
    assert lab.handle_request({"id": 3, "method": "tools/list"},
                              tools)["error"]["code"] == -32600
    note = {"jsonrpc": "2.0", "method": "notifications/cancelled"}
    assert lab.handle_request(note, tools) is None


def test_lab6_chain(lab):
    chain = []
    for n in range(4):
        lab.add_record(chain, {"n": n})
    assert lab.verify_chain(chain) == -1
    chain[2]["body"]["n"] = 99
    assert lab.verify_chain(chain) == 2
    chain[2]["body"]["n"] = 2
    assert lab.verify_chain(chain) == -1
    del chain[1]
    assert lab.verify_chain(chain) == 1
