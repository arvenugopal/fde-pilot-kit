"""Tests for the cost and routing lab. Prices are invented examples."""
import pytest


def test_cost_per_request(lab):
    assert lab.cost_per_request(3000, 400, 1.0, 4.0) == pytest.approx(
        0.0046)
    assert lab.cost_per_request(1_000_000, 0, 2.5, 10) == 2.5
    assert lab.cost_per_request(0, 0, 1, 1) == 0


def test_monthly_cost_plain(lab):
    month = lab.monthly_cost(20_000, 3000, 400, 1.0, 4.0)
    assert month == pytest.approx(2760)


def test_monthly_cost_with_caches(lab):
    cached = lab.monthly_cost(20_000, 3000, 400, 1.0, 4.0,
                              cached_in_tokens=2500)
    assert cached == pytest.approx(1410)
    both = lab.monthly_cost(20_000, 3000, 400, 1.0, 4.0,
                            cached_in_tokens=2500,
                            answer_cache_hit_rate=0.15)
    assert both == pytest.approx(1410 * 0.85)


def test_lru_hit_miss_and_eviction(lab):
    cache = lab.LRUCache(capacity=2)
    assert cache.get("a") is None
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1      # a is now the newest
    cache.put("c", 3)               # evicts b, the oldest
    assert cache.get("b") is None
    assert cache.get("c") == 3
    assert (cache.hits, cache.misses) == (2, 2)


def test_lru_update_keeps_size(lab):
    cache = lab.LRUCache(capacity=1)
    cache.put("a", 1)
    cache.put("a", 2)
    assert cache.get("a") == 2
    assert len(cache.data) == 1


def test_cache_key_separates_users(lab):
    a = lab.cache_key("m", "v1", "team-a", "Refund rules?")
    b = lab.cache_key("m", "v1", "team-b", "Refund rules?")
    c = lab.cache_key("m", "v1", "team-a", "  refund   RULES? ")
    assert a != b
    assert a == c


def req(q, lat):
    return {"needs_quality": q, "max_latency_ms": lat,
            "in_tokens": 3000, "out_tokens": 400}


def test_route_picks_cheapest_that_fits(lab):
    assert lab.route(req(0.75, 1000), lab.MODELS, 0.03)["name"] == \
        "small"
    assert lab.route(req(0.85, 3000), lab.MODELS, 0.03)["name"] == \
        "medium"
    assert lab.route(req(0.92, 5000), lab.MODELS, 0.03)["name"] == \
        "large"


def test_route_none_when_nothing_fits(lab):
    assert lab.route(req(0.92, 1500), lab.MODELS, 0.03) is None
    assert lab.route(req(0.92, 5000), lab.MODELS, 0.02) is None
    assert lab.route(req(0.99, 9000), lab.MODELS, 1.0) is None


def make_models(lab):
    small = lab.FakeModel("small", 0.0005, {"easy": 0.91, "hard": 0.55})
    large = lab.FakeModel("large", 0.0230, {"easy": 0.97, "hard": 0.90})
    return [small, large]


def test_cascade_stops_early_on_easy(lab):
    r = lab.cascade("Opening hours?", make_models(lab), 0.8)
    assert r["model"] == "small"
    assert r["tried"] == ["small"]
    assert r["cost"] == pytest.approx(0.0005)


def test_cascade_escalates_on_hard(lab):
    r = lab.cascade("Check this contract", make_models(lab), 0.8)
    assert r["model"] == "large"
    assert r["tried"] == ["small", "large"]
    assert r["cost"] == pytest.approx(0.0235)


def test_cascade_last_model_always_answers(lab):
    r = lab.cascade("Check this contract", make_models(lab), 0.99)
    assert r["model"] == "large"
    assert r["confidence"] == 0.90
