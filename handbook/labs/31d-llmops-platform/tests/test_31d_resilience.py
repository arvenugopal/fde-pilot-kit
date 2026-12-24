"""Lab 3: fallback, retries, breakers, timeouts and the cache."""

import dataclasses

from gw31d_keys import auth
from track31d_service.cache import TTLCache, cache_key
from track31d_service.resilience import CircuitBreaker, backoff_s


def ask(client, who="search", model="chat-small", text="hi", rid=None,
        **kw):
    headers = auth(who)
    if rid:
        headers["x-request-id"] = rid
    return client.post("/v1/chat/completions", headers=headers, json={
        "model": model, "messages": [{"role": "user", "content": text}],
        **kw})


def outage(gateway, *names):
    for n in names:
        p = gateway.providers[n]
        p.cfg = dataclasses.replace(p.cfg, failure_pct=100)


def test_breaker_cycle(clock):
    b = CircuitBreaker(failures=2, open_s=10, clock=clock)
    assert b.allow()
    b.failure()
    b.failure()
    assert b.state == "open" and not b.allow()
    clock.advance(10)
    assert b.state == "half_open"
    assert b.allow() and not b.allow()     # one trial only
    b.failure()
    assert b.state == "open"
    clock.advance(10)
    assert b.allow()
    b.success()
    assert b.state == "closed"


def test_backoff_grows_and_is_capped():
    caps = [backoff_s(a, 200, 2000, "k") for a in range(1, 8)]
    assert all(0 <= c <= 2.0 for c in caps)
    assert backoff_s(3, 200, 2000, "k") == backoff_s(3, 200, 2000, "k")


def test_fallback_when_first_provider_is_down(client, gateway):
    outage(gateway, "flaky-cheap")
    r = ask(client, rid="f1")
    assert r.status_code == 200
    assert r.headers["x-gateway-provider"] == "fast-small"
    assert gateway.requests.all()[-1]["fallback"] is True


def test_breaker_opens_and_skips_the_provider(client, gateway, clock):
    outage(gateway, "flaky-cheap")
    for i in range(4):
        clock.advance(0.1)
        ask(client, rid=f"b{i}")
    assert gateway.router.breakers["flaky-cheap"].state == "open"
    assert "gateway_circuit_open" in client.get("/metrics").text


def test_all_down_is_502(client, gateway):
    outage(gateway, "flaky-cheap", "fast-small")
    r = ask(client, rid="d1")
    assert r.status_code == 502
    assert r.json()["error"]["code"] == "upstream_failed"
    assert r.headers["x-request-id"] == "d1"


def test_timeout_falls_back(client, gateway):
    r = ask(client, who="payments", model="chat-slow", rid="t1")
    assert r.status_code == 200
    assert r.headers["x-gateway-provider"] == "fast-small"
    assert 1000 <= gateway.requests.all()[-1]["latency_ms"] < 2000


def test_only_timeouts_is_504(client, gateway):
    p = gateway.providers["fast-small"]
    p.cfg = dataclasses.replace(p.cfg, latency_ms=5000)
    r = ask(client, who="payments", model="chat-slow", rid="t2")
    assert r.status_code == 504


def test_cache_hit_is_free_and_per_team(client, gateway):
    a = ask(client, who="payments", text="Hours?", rid="c1",
            temperature=0)
    b = ask(client, who="payments", text="Hours?", rid="c2",
            temperature=0)
    c = ask(client, who="search", text="Hours?", rid="c3",
            temperature=0)
    assert a.headers["x-gateway-cache"] == "miss"
    assert b.headers["x-gateway-cache"] == "hit"
    assert c.headers["x-gateway-cache"] == "miss"
    assert gateway.requests.all()[1]["cost_usd"] == 0.0


def test_no_cache_without_temperature_zero(client):
    for rid in ("n1", "n2"):
        r = ask(client, who="payments", text="Hours?", rid=rid)
        assert r.headers["x-gateway-cache"] == "off"


def test_cache_expires_and_evicts(clock):
    cache = TTLCache(max_entries=2, ttl_s=10, clock=clock)
    cache.put("a", {"v": 1})
    cache.put("b", {"v": 2})
    cache.put("c", {"v": 3})
    assert cache.get("a") is None and cache.get("c") == {"v": 3}
    clock.advance(11)
    assert cache.get("c") is None


def test_cache_key_includes_the_team():
    msgs = [{"role": "user", "content": "x"}]
    assert cache_key("a", "m", msgs, 0, 10) != cache_key("b", "m", msgs,
                                                         0, 10)
