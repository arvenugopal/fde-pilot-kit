"""Tests for the serving lab. No GPU and no network needed."""
import pytest
from fastapi.testclient import TestClient


def test_kv_cache_per_token_8b(lab):
    # 2 (K and V) x 32 layers x 8 KV heads x 128 x 2 bytes
    assert lab.kv_cache_bytes(32, 8, 128, tokens=1, batch=1) == 131_072


def test_kv_cache_scales_with_tokens_and_batch(lab):
    one = lab.kv_cache_bytes(32, 8, 128, tokens=1, batch=1)
    assert lab.kv_cache_bytes(32, 8, 128, 8192, 4) == one * 8192 * 4


def test_kv_cache_fp8_halves_memory(lab):
    full = lab.kv_cache_bytes(32, 8, 128, 1000, 1, bytes_per=2)
    half = lab.kv_cache_bytes(32, 8, 128, 1000, 1, bytes_per=1)
    assert half * 2 == full


def test_max_concurrent(lab):
    per_seq = lab.kv_cache_bytes(32, 8, 128, 8192, 1)
    assert lab.max_concurrent(80, 16.1, per_seq) == 52
    assert lab.max_concurrent(24, 16.1, per_seq) == 5


def test_max_concurrent_no_room(lab):
    assert lab.max_concurrent(16, 16.1, 1_000_000) == 0


def test_batching_small_case(lab):
    result = lab.simulate_batching([12, 3, 3, 3, 10, 2, 2, 9], 4)
    assert result["static_steps"] == 22
    assert result["continuous_steps"] == 14
    assert result["continuous_util"] > result["static_util"]


def test_batching_equal_lengths_no_gain(lab):
    result = lab.simulate_batching([5, 5, 5, 5], 2)
    assert result["static_steps"] == result["continuous_steps"] == 10
    assert result["static_util"] == 1.0


def test_continuous_never_slower(lab):
    lengths = [(i * 7) % 13 + 1 for i in range(40)]
    for slots in (1, 3, 8):
        r = lab.simulate_batching(lengths, slots)
        assert r["continuous_steps"] <= r["static_steps"]


@pytest.fixture
def client(lab):
    return TestClient(lab.make_app())


def test_health_and_models(client):
    assert client.get("/health").json() == {"status": "ok"}
    ids = [m["id"] for m in client.get("/v1/models").json()["data"]]
    assert ids == ["fake-8b"]


def test_chat_shape(client):
    body = {"model": "fake-8b",
            "messages": [{"role": "user", "content": "What is vLLM?"}]}
    data = client.post("/v1/chat/completions", json=body).json()
    assert data["object"] == "chat.completion"
    msg = data["choices"][0]["message"]
    assert msg["role"] == "assistant"
    assert "What is vLLM?" in msg["content"]
    assert data["usage"]["total_tokens"] > 0


def test_unknown_model_is_404(client):
    body = {"model": "gpt-9", "messages": [{"role": "user",
                                            "content": "hi"}]}
    assert client.post("/v1/chat/completions", json=body).status_code \
        == 404


def test_api_key_is_checked(lab):
    secured = TestClient(lab.make_app(api_key="token-abc123"))
    assert secured.get("/v1/models").status_code == 401
    ok = secured.get("/v1/models",
                     headers={"Authorization": "Bearer token-abc123"})
    assert ok.status_code == 200


def test_client_chat_with_testclient(lab, client):
    text = lab.client_chat(client,
                           [{"role": "user", "content": "Ping"}])
    assert text == "You asked: Ping"
