"""Lab 1 and 6: the API shape, validation and deploy files."""

from pathlib import Path

import pytest
import yaml
from gw31d_keys import auth

HERE = Path(__file__).resolve().parent.parent


def test_health_and_ready(client):
    assert client.get("/healthz").json() == {"status": "ok"}
    ready = client.get("/readyz").json()
    assert ready["status"] == "ready" and "chat-small" in ready["routes"]


def test_openai_shape(client):
    r = client.post("/v1/chat/completions", headers=auth("search"), json={
        "model": "chat-large",
        "messages": [{"role": "user", "content": "Hello"}]})
    body = r.json()
    assert body["object"] == "chat.completion"
    assert body["choices"][0]["message"]["role"] == "assistant"
    u = body["usage"]
    assert u["total_tokens"] == u["prompt_tokens"] + u["completion_tokens"]
    assert r.headers["x-request-id"]


def test_models_per_team(client):
    ids = [m["id"] for m in client.get(
        "/v1/models", headers=auth("hr-bot")).json()["data"]]
    assert ids == ["chat-small"]


@pytest.mark.parametrize("body,status", [
    ({"model": "chat-small", "messages": []}, 422),
    ({"model": "chat-small", "messages": [{"role": "x",
                                           "content": "a"}]}, 422),
    ({"model": "chat-small", "max_tokens": 0,
      "messages": [{"role": "user", "content": "a"}]}, 422),
    ({"model": "chat-small",
      "messages": [{"role": "user", "content": "a" * 30000}]}, 413),
])
def test_validation(client, body, status):
    r = client.post("/v1/chat/completions", headers=auth("search"),
                    json=body)
    assert r.status_code == status


def test_no_key(client):
    r = client.post("/v1/chat/completions", json={
        "model": "chat-small", "messages": [{"role": "user",
                                             "content": "a"}]})
    assert r.status_code == 401


def manifests():
    out = []
    for f in sorted((HERE / "k8s").glob("*.yaml")):
        out += [d for d in yaml.safe_load_all(f.read_text()) if d]
    return {d["kind"]: d for d in out}


def test_dockerfile_rules():
    text = (HERE / "Dockerfile").read_text()
    assert text.count("FROM ") >= 2 and "USER 10001" in text
    assert ":latest" not in text


def test_deployment_rules():
    m = manifests()
    pod = m["Deployment"]["spec"]["template"]["spec"]
    c = pod["containers"][0]
    assert pod["securityContext"]["runAsNonRoot"] is True
    assert c["securityContext"]["readOnlyRootFilesystem"] is True
    assert c["securityContext"]["capabilities"]["drop"] == ["ALL"]
    assert c["readinessProbe"]["httpGet"]["path"] == "/readyz"
    assert c["resources"]["requests"]["cpu"]        # HPA needs it
    assert c["resources"]["limits"]["memory"]


def test_hpa_and_friends():
    m = manifests()
    hpa = m["HorizontalPodAutoscaler"]["spec"]
    assert hpa["minReplicas"] >= 2 and hpa["maxReplicas"] > 2
    assert hpa["scaleTargetRef"]["name"] == "llm-gateway"
    assert {"PodDisruptionBudget", "NetworkPolicy", "Service",
            "ConfigMap", "ServiceAccount"} <= set(m)
