"""Lab 6: the API. Auth, limits, probes, metrics, audit, cache, reindex."""

import json
import shutil

import pytest
from keys_31a import ADMIN_KEY, HR_KEY, STAFF_KEY
from fastapi.testclient import TestClient
from rag_service.app import create_app
from rag_service.config import DEFAULT_CORPUS, ConfigError, Settings


class Clock:
    t = 0.0

    def __call__(self):
        return self.t


def client(env, clock=None, **extra):
    settings = Settings.from_env({**env, **extra})
    return TestClient(create_app(settings, clock=clock or Clock()))


def ask(c, key, q, **headers):
    return c.post("/ask", json={"question": q},
                  headers={"X-API-Key": key, **headers})


def test_config_errors_are_all_reported():
    with pytest.raises(ConfigError) as err:
        Settings.from_env({"RAG_TOP_K": "0", "RAG_MODEL": "gpt"})
    text = str(err.value)
    assert "RAG_API_KEYS is required" in text
    assert "RAG_TOP_K" in text and "RAG_MODEL" in text
    with pytest.raises(ConfigError):
        Settings.from_env({"RAG_API_KEYS": json.dumps({"short": {}})})


def test_probes(env):
    c = client(env)
    assert c.get("/healthz").json() == {"status": "ok"}
    assert c.get("/readyz").json()["chunks"] > 0


def test_not_ready_without_documents(env, tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    c = client(env, RAG_CORPUS_DIR=str(empty))
    assert c.get("/readyz").status_code == 503
    assert c.get("/healthz").status_code == 200


def test_auth_and_validation(env):
    c = client(env)
    assert ask(c, "nope-nope-nope-nope", "Leave days?").status_code == 401
    assert ask(c, STAFF_KEY, "Hi").status_code == 422
    assert ask(c, STAFF_KEY, "x" * 600).status_code == 422
    r = c.post("/ask", json={"question": "Leave?", "admin": True},
               headers={"X-API-Key": STAFF_KEY})
    assert r.status_code == 422                 # unknown fields refused
    r = c.post("/ask", content="x" * 9000,
               headers={"X-API-Key": STAFF_KEY,
                        "Content-Type": "application/json"})
    assert r.status_code == 413


def test_answer_acl_and_request_id(env):
    c = client(env)
    r = ask(c, STAFF_KEY, "When are salaries paid?",
            **{"X-Request-ID": "trace-12345678"})
    assert r.json()["refused"] is True
    assert r.headers["x-request-id"] == "trace-12345678"
    assert r.json()["request_id"] == "trace-12345678"
    r = ask(c, HR_KEY, "When are salaries paid?")
    assert "25th" in r.json()["answer"]
    assert len(r.headers["x-request-id"]) == 32  # a new uuid


def test_rate_limit(env):
    clock = Clock()
    c = client(env, clock, RAG_RATE_PER_MIN="2")
    assert ask(c, STAFF_KEY, "Leave days?").status_code == 200
    assert ask(c, STAFF_KEY, "Leave days?").status_code == 200
    r = ask(c, STAFF_KEY, "Leave days?")
    assert r.status_code == 429 and int(r.headers["retry-after"]) >= 1
    assert ask(c, HR_KEY, "Leave days?").status_code == 200  # own bucket
    clock.t += 30
    assert ask(c, STAFF_KEY, "Leave days?").status_code == 200


def test_metrics_format(env):
    c = client(env)
    ask(c, STAFF_KEY, "What is the hotel limit in Singapore?")
    r = c.get("/metrics")
    assert r.headers["content-type"].startswith("text/plain")
    text = r.text
    assert "# TYPE rag_request_seconds histogram" in text
    assert 'rag_request_seconds_bucket{le="+Inf"}' in text
    assert 'rag_answers_total{outcome="answered"} 1' in text


def test_audit_has_no_raw_personal_data(env, tmp_path):
    c = client(env)
    ask(c, STAFF_KEY, "My email is amir@kelapa.example, leave days?")
    lines = (tmp_path / "audit.jsonl").read_text().splitlines()
    record = json.loads(lines[-1])
    assert "amir@kelapa.example" not in lines[-1]
    assert "[EMAIL]" in record["question_masked"]
    assert record["user"] == "amir" and len(record["question_sha256"]) == 64


def test_cache_and_reindex_after_removal(env, tmp_path):
    corpus = tmp_path / "corpus"
    shutil.copytree(DEFAULT_CORPUS, corpus)
    c = client(env, RAG_CORPUS_DIR=str(corpus))
    q = "What is the hotel limit in Singapore?"
    assert ask(c, STAFF_KEY, q).json()["cached"] is False
    assert ask(c, STAFF_KEY, q).json()["cached"] is True
    assert c.post("/admin/reindex",
                  headers={"X-API-Key": STAFF_KEY}).status_code == 403
    (corpus / "travel-policy.md").unlink()
    r = c.post("/admin/reindex", headers={"X-API-Key": ADMIN_KEY})
    assert r.json()["removed"] == ["travel-policy"]
    after = ask(c, STAFF_KEY, q).json()
    assert after["refused"] is True and after["cached"] is False


class Boom:
    name = "boom"

    def generate(self, prompt):
        raise RuntimeError("secret stack detail")


def test_errors_do_not_leak(env):
    app = create_app(Settings.from_env(env), model=Boom())
    c = TestClient(app, raise_server_exceptions=False)
    r = ask(c, STAFF_KEY, "What is the hotel limit in Singapore?")
    assert r.status_code == 500
    assert "secret" not in r.text and "request_id" in r.json()
