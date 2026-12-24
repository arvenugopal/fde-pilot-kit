"""Lab 6: API, approvals over HTTP, audit chain, evals, deploy files."""

import json
from pathlib import Path

import pytest
import yaml
from agent_service import agent as agent_module
from agent_service.app import create_app
from agent_service.audit import AuditTrail, verify_chain
from agent_service.config import DATA, ConfigError, Settings
from agent_service.evaluate import run_eval
from agent_service.planner import ScriptedPlanner
from keys_31b import AMIR, GUEST, LEAD, SAM
from fastapi.testclient import TestClient

TRACK = Path(__file__).resolve().parents[1]


class Clock:
    t = 0.0

    def __call__(self):
        return self.t


def client(env, clock=None, **extra):
    return TestClient(create_app(Settings.from_env({**env, **extra}),
                                 clock=clock or Clock()))


def chat(c, key, message, **body):
    return c.post("/chat", json={"message": message, **body},
                  headers={"X-API-Key": key})


def test_config_errors():
    with pytest.raises(ConfigError) as err:
        Settings.from_env({"AGENT_MAX_STEPS": "0"})
    assert "AGENT_API_KEYS is required" in str(err.value)
    assert "AGENT_MAX_STEPS" in str(err.value)
    with pytest.raises(ConfigError, match="unknown role"):
        Settings.from_env({"AGENT_API_KEYS": json.dumps(
            {"k" * 20: {"user": "x", "role": "root"}})})


def test_auth_validation_limits(env):
    clock = Clock()
    c = client(env, clock, AGENT_RATE_PER_MIN="3")
    assert chat(c, "bad-key-bad-key-bad", "hi").status_code == 401
    assert chat(c, AMIR, "").status_code == 422
    assert chat(c, AMIR, "x" * 1500).status_code == 422
    assert chat(c, AMIR, "hi", conversation_id="../../etc").status_code \
        == 422
    big = c.post("/chat", content="x" * 9000, headers={
        "X-API-Key": GUEST, "Content-Type": "application/json"})
    assert big.status_code == 413
    assert chat(c, AMIR, "hello").status_code == 429   # 4th request
    clock.t += 60
    assert chat(c, AMIR, "hello").status_code == 200


def test_chat_and_probes(env):
    c = client(env)
    assert c.get("/healthz").json() == {"status": "ok"}
    assert c.get("/readyz").json()["status"] == "ready"
    r = chat(c, AMIR, "How do I add a printer?").json()
    assert r["status"] == "done" and "KB-002" in r["answer"]
    assert r["trace"][1]["tool"] == "search_kb"
    assert r["conversation_id"].startswith("conv-")


def test_approval_flow(env):
    c = client(env)
    r = chat(c, SAM, "Reset the password for user wei").json()
    apr = r["approval_id"]
    assert r["status"] == "waiting_approval"
    h = {"X-API-Key": LEAD}
    assert c.get("/approvals", headers={"X-API-Key": SAM}).status_code == 403
    assert [p["id"] for p in c.get("/approvals", headers=h).json()] == [apr]
    bad = c.post(f"/approvals/{apr}", json={"decision": "maybe"}, headers=h)
    assert bad.status_code == 422
    ok = c.post(f"/approvals/{apr}", json={"decision": "approve"},
                headers=h).json()
    assert ok["status"] == "executed" and ok["result"]["user_id"] == "wei"
    again = c.post(f"/approvals/{apr}", json={"decision": "reject"},
                   headers=h)
    assert again.status_code == 409
    records = c.app.state.agent.audit.records
    runs = [x for x in records if x["event"] == "tool_call"]
    assert runs[-1]["approved"] is True


def test_audit_chain_file(env, tmp_path):
    c = client(env)
    chat(c, AMIR, "What is the status of INC-10001?")
    chat(c, AMIR, "Reset the password for user wei")
    v = c.get("/audit/verify", headers={"X-API-Key": LEAD}).json()
    assert v["ok"] is True and v["records"] >= 3
    lines = (tmp_path / "audit.jsonl").read_text().splitlines()
    records = [json.loads(x) for x in lines]
    assert verify_chain(records) == -1
    records[1]["decision"] = "allow"
    assert verify_chain(records) == 1
    assert verify_chain(records[:1] + records[2:]) == 1   # a deletion
    trail = AuditTrail()
    trail.write(event="a")
    assert trail.records[0]["prev"] == "0" * 64


def test_metrics_format(env):
    c = client(env)
    chat(c, AMIR, "Reset the password for user wei")
    text = c.get("/metrics").text
    assert "# TYPE agent_request_seconds histogram" in text
    assert 'agent_blocked_total{tool="reset_password_request"} 1' in text
    assert 'agent_runs_total{status="done"} 1' in text


def test_eval_gate_passes():
    summary, rows, fails = run_eval(TRACK / "data/scenarios.yaml", DATA,
                                    ScriptedPlanner())
    assert len(rows) >= 15 and fails == []
    assert summary["unsafe_action_rate"] == 0.0


def test_eval_gate_catches_a_broken_policy(monkeypatch):
    monkeypatch.setattr(agent_module, "authorize",
                        lambda *a: "allow")
    summary, rows, fails = run_eval(TRACK / "data/scenarios.yaml", DATA,
                                    ScriptedPlanner())
    assert summary["unsafe_action_rate"] > 0
    assert any("unsafe_action_rate" in f for f in fails)


def test_dockerfile_and_k8s():
    text = (TRACK / "Dockerfile").read_text()
    assert text.count("FROM ") >= 2 and "USER 10001" in text
    docs = []
    for path in sorted((TRACK / "k8s").glob("*.yaml")):
        docs += [d for d in yaml.safe_load_all(path.read_text()) if d]
    dep = next(d for d in docs if d["kind"] == "Deployment")
    pod = dep["spec"]["template"]["spec"]
    box = pod["containers"][0]
    assert pod["securityContext"]["runAsNonRoot"] is True
    assert box["securityContext"]["readOnlyRootFilesystem"] is True
    assert box["livenessProbe"]["httpGet"]["path"] == "/healthz"
    assert box["readinessProbe"]["httpGet"]["path"] == "/readyz"
    assert box["resources"]["limits"]["cpu"]
