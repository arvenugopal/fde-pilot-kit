"""Lab 5: eval gate, sticky canary, automatic rollback, promotion."""

import pytest
from gw31d_keys import auth
from track31d_service.registry import (
    CanaryLimits,
    PromptError,
    PromptRegistry,
    Version,
    should_rollback,
)

ADMIN = auth("admin")


def send(client, i, team="payments"):
    return client.post("/v1/chat/completions", headers={
        **auth(team), "x-request-id": f"p{i:03d}"}, json={
        "model": "chat-small", "user": f"cust-{i:03d}",
        "prompt": {"id": "refund-reply", "variables": {"tone": "plain"}},
        "messages": [{"role": "user", "content": "Refund status?"}]})


def test_should_rollback_rules():
    lim = CanaryLimits(min_requests=10, max_error_rate=0.1)
    v = Version(2, "m", "t", "canary", ok=5, errors=4)
    assert should_rollback(v, None, lim) is None          # too early
    v.ok = 8
    assert "error rate" in should_rollback(v, None, lim)
    v = Version(2, "m", "t", "canary", ok=95, errors=5)
    prod = Version(1, "m", "t", "production", ok=100, errors=0)
    assert should_rollback(v, prod, CanaryLimits(10, 0.1, 0.03))


def test_eval_gate_refuses_a_prompt_that_lost_the_facts(client):
    r = client.post("/admin/prompts/refund-reply/canary?version=2"
                    "&percent=20", headers=ADMIN)
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "eval_failed"


def test_canary_needs_the_admin_key(client):
    r = client.post("/admin/prompts/refund-reply/canary?version=3",
                    headers=auth("payments"))
    assert r.status_code == 401


def test_bad_canary_is_rolled_back_automatically(client, gateway, clock):
    r = client.post("/admin/prompts/refund-reply/canary?version=3"
                    "&percent=30", headers=ADMIN)
    assert r.status_code == 200 and r.json()["eval"] >= 0.8
    for i in range(150):
        clock.advance(0.2)
        send(client, i)
    v3 = gateway.prompts.get("refund-reply").versions[3]
    assert v3.stage == "rolled_back"
    assert any("automatic rollback" in e for e in v3.events)
    after = [send(client, 200 + i) for i in range(10)]
    assert all(r.status_code == 200 for r in after)
    assert gateway.requests.all()[-1]["prompt"] == "refund-reply@v1"


def test_canary_is_sticky_per_user():
    reg = PromptRegistry()
    p = reg.get("refund-reply")
    p.versions[3].stage, p.canary_percent = "canary", 50
    picks = {reg.pick("refund-reply", "cust-7").version for _ in range(9)}
    assert len(picks) == 1


def test_promote_needs_enough_requests(client, gateway):
    reg = gateway.prompts
    p = reg.get("refund-reply")
    p.versions[3].stage, p.canary_percent = "canary", 10
    r = client.post("/admin/prompts/refund-reply/promote", headers=ADMIN)
    assert r.status_code == 409
    p.versions[3].ok = 25
    r = client.post("/admin/prompts/refund-reply/promote", headers=ADMIN)
    assert r.json() == {"production": 3}
    assert p.versions[1].stage == "retired"


def test_missing_variable_is_a_400(client):
    r = client.post("/v1/chat/completions", headers=auth("payments"),
                    json={"model": "chat-small",
                          "prompt": {"id": "refund-reply"},
                          "messages": [{"role": "user", "content": "x"}]})
    assert r.status_code == 400
    assert "missing variable" in r.json()["error"]["message"]


def test_unknown_prompt():
    with pytest.raises(PromptError):
        PromptRegistry().pick("nope", "k")


def test_prompt_model_must_be_allowed_for_the_team(client, gateway):
    p = gateway.prompts.get("refund-reply")
    p.versions[3].stage, p.canary_percent = "canary", 100
    r = send(client, 1, team="search")        # search has no chat-cheap
    assert r.status_code == 403
