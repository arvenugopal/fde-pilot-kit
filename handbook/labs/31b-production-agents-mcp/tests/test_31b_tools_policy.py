"""Lab 1 and 3: schemas, validation, policy, approvals, idempotency."""

import pytest
from agent_service.config import DATA
from agent_service.policy import (ApprovalError, ApprovalStore, authorize,
                                  idempotency_key)
from agent_service.tools import (REGISTRY, SCHEMAS, Backend, Context,
                                 ToolProblem, validate)


def test_validate():
    s = SCHEMAS["create_ticket"]
    good = {"summary": "Screen broken", "priority": "low",
            "category": "hardware"}
    assert validate(s, good) == []
    errs = validate(s, {"summary": "x", "priority": "urgent", "extra": 1})
    text = " ".join(errs)
    assert "missing required field 'category'" in text
    assert "unknown field 'extra'" in text
    assert "too short" in text and "must be one of" in text
    assert validate(SCHEMAS["get_ticket"], {"ticket_id": 10001}) == [
        "'ticket_id' must be a string"]
    assert "wrong format" in validate(SCHEMAS["get_ticket"],
                                      {"ticket_id": "INC-1"})[0]
    assert validate(s, "not a dict") == ["arguments must be a JSON object"]


def test_registry_shapes():
    assert sorted(REGISTRY) == ["create_ticket", "get_ticket",
                                "reset_password_request", "search_kb"]
    assert REGISTRY["reset_password_request"].risky
    mcp = REGISTRY["get_ticket"].as_mcp()
    assert set(mcp) == {"name", "title", "description", "inputSchema"}


@pytest.mark.parametrize("role,tool,args,user,want", [
    ("guest", "search_kb", {}, "v", "allow"),
    ("guest", "create_ticket", {}, "v", "deny"),
    ("employee", "get_ticket", {}, "amir", "allow"),
    ("employee", "reset_password_request", {"user_id": "amir"}, "amir",
     "approve"),
    ("employee", "reset_password_request", {"user_id": "wei"}, "amir",
     "deny"),
    ("helpdesk", "reset_password_request", {"user_id": "wei"}, "sam",
     "approve"),
    ("lead", "create_ticket", {}, "lin", "deny"),
    ("admin", "search_kb", {}, "x", "deny"),        # unknown role
])
def test_authorize(role, tool, args, user, want):
    assert authorize(role, tool, REGISTRY[tool].risky, args, user) == want


def test_approvals():
    t = [0.0]
    store = ApprovalStore(ttl_s=60, clock=lambda: t[0])
    a = store.request("reset_password_request", {"user_id": "amir"},
                      "amir", "employee", "c1")
    again = store.request("reset_password_request", {"user_id": "amir"},
                          "amir", "employee", "c1")
    assert a.id == again.id and a.id.startswith("APR-")
    with pytest.raises(ApprovalError, match="may not approve"):
        store.decide(a.id, "sam", "helpdesk", True)
    with pytest.raises(ApprovalError, match="own request"):
        store.decide(a.id, "amir", "lead", True)
    t[0] = 61
    with pytest.raises(ApprovalError, match="expired"):
        store.decide(a.id, "lin", "lead", True)
    b = store.request("reset_password_request", {"user_id": "amir"},
                      "amir", "employee", "c2")
    assert store.decide(b.id, "lin", "lead", True).status == "approved"
    b.args["user_id"] = "wei"                      # changed after the yes
    with pytest.raises(ApprovalError, match="changed"):
        store.check_unchanged(b)


def test_idempotency_and_object_access():
    k1 = idempotency_key("c1", "create_ticket", {"a": 1, "b": 2})
    assert k1 == idempotency_key("c1", "create_ticket", {"b": 2, "a": 1})
    assert k1 != idempotency_key("c2", "create_ticket", {"a": 1, "b": 2})
    be = Backend.load(DATA)
    amir = Context("amir", "employee", "c1")
    args = {"summary": "Screen broken", "priority": "low",
            "category": "hardware"}
    one = be.create_ticket(args, amir, k1)
    two = be.create_ticket(args, amir, k1)
    assert one["id"] == two["id"] and two["repeat"] is True
    with pytest.raises(ToolProblem, match="not found"):
        be.get_ticket({"ticket_id": "INC-10003"}, amir)
    sam = Context("sam", "helpdesk")
    assert be.get_ticket({"ticket_id": "INC-10003"}, sam)["requester"] == \
        "priya"
