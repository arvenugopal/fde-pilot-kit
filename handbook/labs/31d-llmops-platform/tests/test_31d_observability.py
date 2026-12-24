"""Lab 4: logs without prompts, traces, metrics, reports and SLOs."""

import pytest
from gw31d_keys import auth
from track31d_service.observability import cost_report, percentile, slo_report


def ask(client, who="payments", text="hi", rid="r1", **headers):
    return client.post("/v1/chat/completions",
                       headers={**auth(who), "x-request-id": rid,
                                **headers},
                       json={"model": "chat-small", "messages": [
                           {"role": "user", "content": text}]})


def test_percentile_nearest_rank():
    data = list(range(1, 101))
    assert percentile(data, 50) == 50
    assert percentile(data, 95) == 95
    assert percentile([7], 99) == 7
    assert percentile([], 50) == 0.0


def test_request_log_has_no_prompt_by_default(client, gateway):
    ask(client, text="secret plan 9123 4567")
    row = gateway.requests.all()[-1]
    assert "prompt_text" not in row
    assert "secret" not in str(row)
    assert {"team", "provider", "latency_ms", "cost_usd"} <= set(row)


def test_prompt_logging_is_masked_when_on(env, clock):
    from fastapi.testclient import TestClient
    from track31d_service.app import Gateway, create_app
    from track31d_service.config import Settings
    env["GATEWAY_LOG_PROMPTS"] = "true"
    gw = Gateway(Settings.from_env(env), clock=clock)
    c = TestClient(create_app(gw.s, gw))
    ask(c, text="call me on 9123 4567")
    assert gw.requests.all()[-1]["prompt_text"] == "call me on [PHONE]"


def test_trace_continues_the_callers_trace(client):
    caller = "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01"
    r = ask(client, traceparent=caller)
    tp = r.headers["traceparent"]
    assert tp.startswith("00-4bf92f3577b34da6a3ce929d0e0e4736-")
    t = client.get("/admin/traces/4bf92f3577b34da6a3ce929d0e0e4736",
                   headers=auth("admin")).json()
    names = [s["name"] for s in t["spans"]]
    assert names[0] == "gateway.request" and "provider.call" in names
    assert t["spans"][0]["parent_id"] == "00f067aa0ba902b7"


def test_bad_traceparent_starts_a_new_trace(client):
    r = ask(client, traceparent="garbage")
    assert len(r.headers["traceparent"].split("-")[1]) == 32


def test_admin_needs_the_admin_key(client):
    assert client.get("/admin/report",
                      headers=auth("payments")).status_code == 401
    assert client.get("/admin/report",
                      headers=auth("admin")).status_code == 200


def test_metrics_text(client):
    ask(client)
    text = client.get("/metrics").text
    assert "# TYPE gateway_requests_total counter" in text
    assert 'gateway_requests_total{model="chat-small",status="200",' \
           'team="payments"} 1' in text
    assert 'gateway_request_seconds_bucket{model="chat-small",' \
           'le="+Inf"} 1' in text
    assert "user=" not in text and "request_id" not in text


def test_cost_report_per_team(client, clock):
    for i in range(3):
        clock.advance(1)
        ask(client, who="payments", rid=f"p{i}")
    ask(client, who="search", rid="s1")
    rep = client.get("/admin/report", headers=auth("admin")).json()
    teams = {t["team"]: t for t in rep["teams"]}
    assert teams["payments"]["requests"] == 3
    assert teams["search"]["requests"] == 1
    assert teams["payments"]["cost_usd"] > 0
    assert teams["payments"]["p95_ms"] >= teams["payments"]["p50_ms"]


def test_slo_ignores_429_and_counts_5xx():
    rows = [{"status": 200, "latency_ms": 100}] * 196 + \
        [{"status": 429, "latency_ms": 1}] * 50 + \
        [{"status": 502, "latency_ms": 9}] * 4
    slo = slo_report(rows, target=0.99)
    assert slo["requests"] == 200
    assert slo["availability"] == pytest.approx(0.98)
    assert slo["error_budget_left"] == pytest.approx(-1.0)


def test_cost_report_counts_errors_and_rejections():
    rows = [{"team": "a", "status": 200, "latency_ms": 5, "cost_usd": 1},
            {"team": "a", "status": 429, "latency_ms": 1},
            {"team": "a", "status": 502, "latency_ms": 9}]
    (row,) = cost_report(rows)
    assert (row["errors"], row["rejected"], row["cost_usd"]) == (1, 1, 1)
