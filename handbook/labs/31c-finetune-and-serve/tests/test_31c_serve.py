"""Lab 6: the registry and the OpenAI-style service."""

import hashlib
import json
import time

import pytest
from fastapi.testclient import TestClient
from track31c_pipeline import evaluate
from track31c_pipeline.config import ConfigError, Settings
from track31c_pipeline.registry import (
    Registry,
    RegistryError,
    canary_bucket,
    pick_route,
)
from track31c_pipeline.schema import parse_ticket
from track31c_pipeline.serve import create_app

KEY = "tk-test-key"
AUTH = {"Authorization": f"Bearer {KEY}"}
MSG = {"role": "user", "content": "I lost my debit card yesterday."}


def make_registry(built, path, canary=0):
    reg = Registry(path, clock=lambda: 0)
    for v in ("v0", "v1", "v2"):
        reg.register(v, built["out"] / "models" / v, built["metrics"][v])
    assert reg.promote("v1")[0]
    reg.set_canary(canary)
    reg.save()
    return path


def settings(path, **extra):
    env = {"TICKET_REGISTRY": str(path),
           "TICKET_API_KEY_SHA256": hashlib.sha256(KEY.encode()).hexdigest(),
           "TICKET_LOG_LEVEL": "ERROR", **extra}
    return Settings.from_env(env)


@pytest.fixture
def client(built, tmp_path):
    path = make_registry(built, tmp_path / "registry.json", canary=25)
    return TestClient(create_app(settings(path)))


def chat(client, model="ticket-tagger", user="u1", msg=MSG, **kw):
    body = {"model": model, "user": user, "messages": [msg], **kw}
    return client.post("/v1/chat/completions", json=body, headers=AUTH)


def test_gate_refuses_the_base_model(built, tmp_path):
    reg = Registry(tmp_path / "r.json")
    reg.register("v0", built["out"] / "models" / "v0",
                 built["metrics"]["v0"])
    ok, why = reg.promote("v0")
    assert not ok and why and reg.get("v0")["stage"] == "rejected"


def test_versions_are_final(built, tmp_path):
    reg = Registry(tmp_path / "r.json")
    reg.register("v1", built["out"] / "models" / "v1",
                 built["metrics"]["v1"])
    with pytest.raises(RegistryError):
        reg.register("v1", built["out"] / "models" / "v1",
                     built["metrics"]["v1"])


def test_rollback_restores_the_previous_version(built, tmp_path):
    reg = Registry(make_registry(built, tmp_path / "r.json"))
    assert reg.promote("v2")[0]
    assert reg.rollback() == "v1"
    assert reg.in_stage("production")["version"] == "v1"
    assert reg.get("v2")["stage"] == "rolled_back"
    with pytest.raises(RegistryError):
        reg.rollback()


def test_canary_is_sticky_and_close_to_the_percent():
    assert pick_route("cust-1", 30) == pick_route("cust-1", 30)
    share = sum(pick_route(f"c{i}", 20) == "canary"
                for i in range(2000)) / 2000
    assert 0.17 < share < 0.23
    assert 0 <= canary_bucket("x") < 100


def test_health_and_ready(client):
    assert client.get("/healthz").json() == {"status": "ok"}
    ready = client.get("/readyz").json()
    assert ready["production"] == "v1" and ready["staging"] == "v2"


def test_key_is_required(client):
    r = client.post("/v1/chat/completions", json={
        "model": "ticket-tagger", "messages": [MSG]})
    assert r.status_code == 401
    assert r.json()["error"]["code"] == "unauthorised"
    bad = {"Authorization": "Bearer wrong"}
    assert client.get("/v1/models", headers=bad).status_code == 401


def test_chat_returns_an_openai_shaped_valid_ticket(client):
    r = chat(client, user="steady-user")
    assert r.status_code == 200
    body = r.json()
    assert body["object"] == "chat.completion"
    ticket = parse_ticket(body["choices"][0]["message"]["content"])
    assert ticket["category"] == "card_lost"
    assert ticket["product"] == "debit_card"
    assert body["usage"]["total_tokens"] > 0
    assert r.headers["x-model-version"] in {"v1", "v2"}


def test_pinned_version_and_unknown_model(client):
    r = chat(client, model="ticket-tagger@v2")
    assert r.headers["x-route"] == "canary"
    assert chat(client, model="gpt-x").status_code == 404
    ids = [m["id"] for m in client.get("/v1/models",
                                       headers=AUTH).json()["data"]]
    assert "ticket-tagger@v1" in ids


def test_same_user_same_route(client):
    routes = {chat(client, user="sticky").headers["x-route"]
              for _ in range(5)}
    assert len(routes) == 1


@pytest.mark.parametrize("msg,status", [
    ({"role": "user", "content": "x" * 3000}, 413),
    ({"role": "user", "content": "   "}, 422),
    ({"role": "robot", "content": "hi"}, 422),
])
def test_input_validation(client, msg, status):
    assert chat(client, msg=msg).status_code == status


def test_pii_is_masked_before_the_model(client):
    msg = {"role": "user", "content": "Lost my atm card, call 9876 5432"}
    assert chat(client, msg=msg).status_code == 200
    text = client.get("/metrics").text
    assert 'ticket_pii_masked_total{kind="PHONE"} 1' in text


def test_metrics_are_prometheus_text(client):
    chat(client)
    r = client.get("/metrics")
    assert r.headers["content-type"].startswith("text/plain")
    assert "# TYPE ticket_requests_total counter" in r.text
    assert "ticket_request_seconds_bucket" in r.text
    assert 'le="+Inf"' in r.text


def test_drift_endpoint(client):
    for _ in range(5):
        chat(client)
    d = client.get("/admin/drift", headers=AUTH).json()
    assert d["requests"] == 5 and d["status"] in {"stable", "watch",
                                                  "act"}


def test_reload_picks_up_a_rollback(built, tmp_path):
    path = make_registry(built, tmp_path / "r.json")
    c = TestClient(create_app(settings(path)))
    reg = Registry(path)
    reg.promote("v2")
    reg.save()
    assert c.post("/admin/reload", headers=AUTH).json()[
        "production"] == "v2"
    reg = Registry(path)
    reg.rollback()
    reg.save()
    c.post("/admin/reload", headers=AUTH)
    assert c.get("/readyz").json()["production"] == "v1"


def test_bad_reload_keeps_the_old_model(built, tmp_path):
    path = make_registry(built, tmp_path / "r.json")
    c = TestClient(create_app(settings(path)))
    data = json.loads(path.read_text())
    data["versions"][1]["manifest_sha256"] = "0" * 64
    path.write_text(json.dumps(data))
    assert c.post("/admin/reload", headers=AUTH).status_code == 409
    assert c.get("/readyz").json()["production"] == "v1"
    assert chat(c).status_code == 200


def test_not_ready_without_production(built, tmp_path):
    reg = Registry(tmp_path / "r.json")
    reg.register("v1", built["out"] / "models" / "v1",
                 built["metrics"]["v1"])
    reg.save()
    c = TestClient(create_app(settings(tmp_path / "r.json")))
    assert c.get("/healthz").status_code == 200
    assert c.get("/readyz").status_code == 503
    assert chat(c).status_code == 503


def test_slow_model_times_out(built, tmp_path, monkeypatch):
    path = make_registry(built, tmp_path / "r.json")
    from track31c_pipeline.models import LinearTicketModel
    real = LinearTicketModel.complete

    def slow(self, messages):
        time.sleep(0.3)
        return real(self, messages)

    monkeypatch.setattr(LinearTicketModel, "complete", slow)
    c = TestClient(create_app(settings(path, TICKET_TIMEOUT_S="0.05")))
    r = chat(c)
    assert r.status_code == 504 and r.json()["error"]["code"] == "timeout"


@pytest.mark.parametrize("env,needle", [
    ({}, "TICKET_REGISTRY is required"),
    ({"TICKET_REGISTRY": "/nope.json"}, "not found"),
    ({"TICKET_API_KEY_SHA256": "abc"}, "not a sha256"),
    ({"TICKET_TIMEOUT_S": "fast"}, "not a float"),
    ({"TICKET_MAX_INPUT_CHARS": "5"}, "must be in"),
])
def test_bad_settings_stop_the_start(built, tmp_path, env, needle):
    path = make_registry(built, tmp_path / "r.json")
    base = {"TICKET_REGISTRY": str(path), "TICKET_API_KEY_SHA256":
            hashlib.sha256(b"k").hexdigest()}
    if env == {}:
        base.pop("TICKET_REGISTRY")
    with pytest.raises(ConfigError, match=needle):
        Settings.from_env({**base, **env})


def test_served_answers_match_the_offline_eval(built, tmp_path):
    path = make_registry(built, tmp_path / "r.json")
    c = TestClient(create_app(settings(path)))
    hits = 0
    for row in built["test"]:
        r = chat(c, model="ticket-tagger@v1",
                 msg={"role": "user", "content": row["text"]})
        hits += json.loads(r.json()["choices"][0]["message"][
            "content"]) == row["ticket"]
    offline = built["metrics"]["v1"]["all_fields_exact"]
    assert hits / len(built["test"]) == pytest.approx(offline)
    assert evaluate.gate(built["metrics"]["v1"])[0]
