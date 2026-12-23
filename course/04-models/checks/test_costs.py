from pathlib import Path

import httpx
import pytest
from conftest import load_module

HERE = Path(__file__).resolve().parents[1]

ROWS = [
    {
        "label": "baseline:extractive",
        "score": 0.82,
        "avg_in": 0,
        "avg_out": 0,
        "price_in": 0,
        "price_out": 0,
        "p95_ms": 3,
    },
    {
        "label": "ollama:qwen2.5:7b",
        "score": 0.91,
        "avg_in": 1800,
        "avg_out": 120,
        "price_in": 0,
        "price_out": 0,
        "p95_ms": 4200,
    },
    {
        "label": "hosted:small",
        "score": 0.93,
        "avg_in": 1800,
        "avg_out": 120,
        "price_in": 0.15,
        "price_out": 0.6,
        "p95_ms": 1500,
    },
    {
        "label": "hosted:large",
        "score": 0.97,
        "avg_in": 1800,
        "avg_out": 120,
        "price_in": 4.0,
        "price_out": 20.0,
        "p95_ms": 2600,
    },
]


@pytest.fixture
def costs():
    return load_module(HERE, "costs")


def test_monthly_cost(costs):
    assert costs.monthly_cost(1000, 500, 2.0, 8.0, 1000) == pytest.approx(1000 * (0.002 + 0.004))
    assert costs.monthly_cost(1800, 120, 0, 0, 50_000) == 0


def test_p95_nearest_rank(costs):
    assert costs.p95(list(range(1, 101))) == 95
    assert costs.p95([5]) == 5
    assert costs.p95([3, 1, 2]) == 3


def test_pick_within_budget(costs):
    assert costs.pick_within_budget(ROWS, 20_000, budget=1_000, min_quality=0.9) == "hosted:large"
    assert costs.pick_within_budget(ROWS, 20_000, budget=100, min_quality=0.9) == "hosted:small"
    assert costs.pick_within_budget(ROWS, 20_000, budget=100, min_quality=0.95) is None
    tie = [dict(ROWS[2], score=0.9), dict(ROWS[1], score=0.9)]
    assert costs.pick_within_budget(tie, 20_000, budget=100, min_quality=0.8) == "ollama:qwen2.5:7b"


def test_challenge_cascade_if_present(costs):
    try:
        c = costs.cascade_cost(ROWS[2], ROWS[3], 10_000, 0.2)
    except NotImplementedError:
        pytest.skip("challenge not attempted")
    small = costs.monthly_cost(1800, 120, 0.15, 0.6, 10_000)
    large = costs.monthly_cost(1800, 120, 4.0, 20.0, 10_000)
    assert c == pytest.approx(small + 0.2 * large)
    assert costs.cascade_cost(ROWS[2], ROWS[3], 10_000, 0.0) == pytest.approx(small)


def test_live_pick_with_ollama_if_running(demo_copy):
    try:
        tags = httpx.get("http://localhost:11434/api/tags", timeout=1).json()
    except Exception:
        pytest.skip("Ollama is not running; this part is optional")
    if not any(m.get("name", "").startswith("llama3.2:3b") for m in tags.get("models", [])):
        pytest.skip("run: ollama pull llama3.2:3b")
    from fdekit.config import load
    from fdekit.picker import pick

    result = pick(
        load(demo_copy),
        [{"provider": "baseline", "name": "extractive"}, {"provider": "ollama", "name": "llama3.2:3b"}],
    )
    assert all(r.status == "ok" for r in result.rows)
