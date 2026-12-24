"""Tests for the containers lab: the Dockerfile linter and the app."""

import importlib.util
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

HERE = Path(__file__).resolve().parent


def rules(findings):
    return sorted({f["rule"] for f in findings})


# ---- the linter (starter.py or solution.py) ----

def test_real_dockerfile_is_clean(lab):
    text = (HERE / "Dockerfile").read_text()
    assert lab.lint_dockerfile(text) == []


def test_bad_dockerfile_finds_every_rule(lab):
    text = (HERE / "samples" / "bad.Dockerfile").read_text()
    found = lab.lint_dockerfile(text)
    assert rules(found) == ["DF001", "DF002", "DF003", "DF004",
                            "DF005", "DF006"]
    secrets = [f for f in found if f["rule"] == "DF004"]
    assert len(secrets) == 2                    # the ENV and the ARG


def test_user_root_at_the_end_is_flagged(lab):
    text = (HERE / "samples" / "root.Dockerfile").read_text()
    assert rules(lab.lint_dockerfile(text)) == ["DF002"]


def test_untagged_base_but_stage_name_is_fine(lab):
    text = (HERE / "samples" / "untagged.Dockerfile").read_text()
    found = lab.lint_dockerfile(text)
    assert rules(found) == ["DF001"]
    assert found[0]["line"] == 1


@pytest.mark.parametrize("line", [
    "FROM python:3.12-slim",
    "FROM python@sha256:" + "a" * 64,
    "FROM registry.example.com:5000/team/app:1.4.2",
    "FROM --platform=linux/amd64 python:3.12-slim AS build",
])
def test_pinned_images_pass(lab, line):
    text = f"{line}\nUSER 10001\nHEALTHCHECK CMD [\"true\"]\n"
    assert lab.lint_dockerfile(text) == []


def test_registry_port_is_not_a_tag(lab):
    text = "FROM registry.example.com:5000/team/app\nUSER 1\n" \
           "HEALTHCHECK CMD [\"true\"]\n"
    assert rules(lab.lint_dockerfile(text)) == ["DF001"]


def test_plain_env_is_fine(lab):
    text = ("FROM python:3.12-slim\nENV MAX_BODY_BYTES=4096 PORT=8080\n"
            "USER 10001\nHEALTHCHECK CMD [\"true\"]\n")
    assert lab.lint_dockerfile(text) == []


# ---- the app (the same for starter and solution) ----

def load_app():
    path = HERE / "app" / "main.py"
    spec = importlib.util.spec_from_file_location("policy_app_12f", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["policy_app_12f"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("OLLAMA_MODEL", raising=False)
    with TestClient(load_app().app) as c:     # runs the lifespan
        yield c


def test_healthz(client):
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_readyz_after_startup(client):
    r = client.get("/readyz")
    assert r.status_code == 200
    assert r.json() == {"status": "ready", "model": "fake-policy-model-v1"}


def test_ask_answers_with_a_source(client):
    r = client.post("/ask", json={"question": "How much annual leave?"})
    assert r.status_code == 200
    body = r.json()
    assert body["sources"] == ["HR-01"]
    assert "20 days" in body["answer"]


def test_ask_unknown_says_not_found(client):
    r = client.post("/ask", json={"question": "What is the canteen menu?"})
    assert r.json()["sources"] == []


def test_ask_validates_the_request(client):
    assert client.post("/ask", json={"q": "hi there"}).status_code == 422
    assert client.post("/ask", json={"question": "x" * 501}).status_code \
        == 422


def test_large_body_is_rejected(client):
    big = '{"question": "' + "a" * 5000 + '"}'
    r = client.post("/ask", content=big,
                    headers={"content-type": "application/json"})
    assert r.status_code == 413
