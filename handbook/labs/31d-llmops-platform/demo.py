"""Track 4 end to end: an internal LLM gateway, lab by lab.

    python3 handbook/labs/31d-llmops-platform/demo.py          # all
    python3 handbook/labs/31d-llmops-platform/demo.py --lab 3  # one

A fake clock moves time forward instead of waiting, so the whole run
takes about a second and prints the same numbers every time.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from fastapi.testclient import TestClient  # noqa: E402
from service.app import Gateway, create_app  # noqa: E402
from service.clock import FakeClock  # noqa: E402
from service.config import Settings  # noqa: E402
from service.observability import cost_report, slo_report  # noqa: E402

KEYS = {"payments": "gw-payments-demo", "hr-bot": "gw-hrbot-demo",
        "search": "gw-search-demo", "admin": "gw-admin-demo"}


def show(*parts) -> None:
    """print(), but long lines wrap at 76 so they fit a book page."""
    for line in " ".join(str(p) for p in parts).split("\n"):
        if len(line) > 76:
            line = textwrap.fill(line, 76, subsequent_indent="    ",
                                 break_long_words=False,
                                 break_on_hyphens=False)
        print(line)


def auth(who):
    return {"Authorization": f"Bearer {KEYS[who]}"}


def setup():
    env = {"GATEWAY_ADMIN_KEY_SHA256":
           hashlib.sha256(KEYS["admin"].encode()).hexdigest(),
           "GATEWAY_LOG_LEVEL": "ERROR"}
    clock = FakeClock()
    gw = Gateway(Settings.from_env(env), clock=clock, trace_seed=7)
    return gw, clock, TestClient(create_app(gw.s, gw))


def ask(client, who, model="chat-small", text="Hello", rid=None, **kw):
    body = {"model": model, "messages": [{"role": "user",
                                          "content": text}], **kw}
    headers = auth(who)
    if rid:
        headers["x-request-id"] = rid
    return client.post("/v1/chat/completions", json=body, headers=headers)


def lab1():
    gw, clock, c = setup()
    show("== Lab 1: one endpoint, many providers ==")
    for team in ("payments", "hr-bot"):
        ids = [m["id"] for m in
               c.get("/v1/models", headers=auth(team)).json()["data"]]
        show(f"{team} may use: {ids}")
    r = ask(c, "payments", text="What is a standing order?", rid="r-001")
    body = r.json()
    show("status", r.status_code, "| provider",
          r.headers["x-gateway-provider"], "| cost USD",
          r.headers["x-gateway-cost-usd"])
    show("answer:", body["choices"][0]["message"]["content"][:60])
    show("usage:", body["usage"])
    bad = c.post("/v1/chat/completions", json={
        "model": "chat-small", "messages": [{"role": "user",
                                             "content": "hi"}]},
        headers={"Authorization": "Bearer wrong-key"})
    show("wrong key ->", bad.status_code, bad.json()["error"]["code"])
    row = gw.requests.all()[0]
    keep = ("request_id", "team", "model", "provider", "status",
            "latency_ms", "tokens_in", "tokens_out", "cost_usd")
    show("log line:", json.dumps({k: row[k] for k in keep}))
    show("prompt text in the log:", "prompt_text" in row)


def lab2():
    gw, clock, c = setup()
    show("== Lab 2: policy ==")
    r = ask(c, "hr-bot", model="chat-large")
    show("hr-bot asks for chat-large ->", r.status_code,
          r.json()["error"]["code"])
    codes = [ask(c, "hr-bot", rid=f"b{i}").status_code for i in range(5)]
    last = ask(c, "hr-bot", rid="b5")
    show("hr-bot sends 6 at once ->", codes + [last.status_code],
          "Retry-After", last.headers.get("retry-after"))
    clock.advance(1.0)
    show("one second later ->", ask(c, "hr-bot", rid="b6").status_code)
    text = ("My card 4111 1111 1111 1111 was charged twice. NRIC "
            "S1234567D, call 9123 4567. Order 1234 5678 9012 3456.")
    r = ask(c, "payments", text=text, rid="p1")
    seen = r.json()["choices"][0]["message"]["content"]
    show("the provider saw:", seen.split("Based on: ")[1])
    big = "word " * 900                       # about 1,125 tokens
    out = []
    for i in range(8):
        clock.advance(1.0)
        res = ask(c, "hr-bot", text=big, rid=f"q{i}")
        out.append(res.status_code if res.status_code == 200
                   else res.json()["error"]["code"])
    show("hr-bot, big prompts ->", out)
    use = gw.ledger.usage(gw.s.teams["hr-bot"])
    show(f"hr-bot used {use['tokens']} of 5000 tokens; the check adds "
          "the next prompt and max_tokens")
    spent = []
    for i in range(80):
        clock.advance(0.3)
        res = ask(c, "payments", model="chat-large", text="Summarise "
                  "our card fees", rid=f"m{i}", max_tokens=8000)
        if res.status_code != 200:
            spent.append(f"request {i + 1}: {res.json()['error']['code']}")
            break
    use = gw.ledger.usage(gw.s.teams["payments"])
    show("payments with max_tokens=8000 on chat-large ->", spent[0])
    show(f"payments spent USD {use['usd']:.4f} of 0.50 "
          f"({use['usd_ratio']:.1%}); the next call could cost 0.1441")


def lab3():
    gw, clock, c = setup()
    show("== Lab 3: routing and resilience ==")
    served = {}
    for i in range(100):
        clock.advance(0.25)
        r = ask(c, "search", rid=f"s{i:03d}")
        p = r.headers.get("x-gateway-provider", r.status_code)
        served[p] = served.get(p, 0) + 1
    rows = gw.requests.all()
    show("100 calls to chat-small, served by:", served)
    show("calls with a retry or fallback:",
          sum(r["attempts"] > 1 for r in rows),
          "| fell back to fast-small:", sum(r["fallback"] for r in rows))
    tried = {}
    for row in gw.metrics.values:
        if row[0] == "gateway_provider_attempts_total":
            lab = dict(row[1])
            tried.setdefault(lab["provider"], []).append(
                f"{lab['outcome']} {gw.metrics.values[row]:.0f}")
    for name, parts in sorted(tried.items()):
        show(f"  {name}: {', '.join(sorted(parts))}")
    gw, clock, c = setup()                      # fresh breakers
    cfg = gw.providers["flaky-cheap"].cfg
    gw.providers["flaky-cheap"].cfg = dataclasses.replace(
        cfg, failure_pct=100)                  # an outage
    states = []
    for i in range(6):
        clock.advance(0.25)
        ask(c, "search", rid=f"o{i}")
        states.append(gw.router.breakers["flaky-cheap"].state)
    show("outage, breaker after each call:", states)
    lat = [r["latency_ms"] for r in gw.requests.all()]
    show("latency (ms):", lat[:3], "then", lat[3:],
          "<- open: no time lost")
    gw.providers["flaky-cheap"].cfg = cfg        # provider is back
    clock.advance(31)
    show("31 s later:", gw.router.breakers["flaky-cheap"].state)
    ask(c, "search", rid="o-trial")
    show("after one good trial call:",
          gw.router.breakers["flaky-cheap"].state)
    r = ask(c, "payments", model="chat-slow", rid="slow1")
    row = gw.requests.all()[-1]
    show("chat-slow (2.5 s provider, 1 s timeout) ->", r.status_code,
          "via", r.headers["x-gateway-provider"], f"in "
          f"{row['latency_ms']:.0f} ms")
    a = ask(c, "payments", text="Opening hours?", rid="c1", temperature=0)
    b = ask(c, "payments", text="Opening hours?", rid="c2", temperature=0)
    d = ask(c, "search", text="Opening hours?", rid="c3", temperature=0)
    show("cache: payments", a.headers["x-gateway-cache"], "then",
          b.headers["x-gateway-cache"], "| search (other team)",
          d.headers["x-gateway-cache"])
    show("cost of the hit:", gw.requests.all()[-2]["cost_usd"])


def traffic(gw, clock, c, n=300, start=0):
    teams = ["payments", "search", "hr-bot"]
    models = {"payments": ["chat-small", "chat-large"],
              "search": ["chat-small", "chat-large"],
              "hr-bot": ["chat-small"]}
    for i in range(start, start + n):
        clock.advance(0.2)
        team = teams[i % 3]
        model = models[team][(i // 3) % len(models[team])]
        ask(c, team, model=model, text=f"Question {i % 40} about fees",
            rid=f"t{i:04d}", temperature=0 if i % 5 == 0 else None)


def lab4():
    gw, clock, c = setup()
    traffic(gw, clock, c)
    show("== Lab 4: observability ==")
    rows = gw.requests.all()
    show(f"{'team':<10}{'reqs':>5}{'err':>5}{'429':>5}{'hits':>5}"
          f"{'tokens':>8}{'USD':>10}{'p50 ms':>8}{'p95 ms':>8}")
    for t in cost_report(rows):
        show(f"{t['team']:<10}{t['requests']:>5}{t['errors']:>5}"
              f"{t['rejected']:>5}{t['cache_hits']:>5}{t['tokens']:>8}"
              f"{t['cost_usd']:>10.5f}{t['p50_ms']:>8.0f}"
              f"{t['p95_ms']:>8.0f}")
    slo = slo_report(rows)
    show(f"SLO: availability {slo['availability']:.4f} (target "
          f"{slo['target']}), error budget left "
          f"{slo['error_budget_left']:.0%}, p95 {slo['p95_ms']:.0f} ms")
    caller = "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01"
    r = c.post("/v1/chat/completions", json={
        "model": "chat-small",
        "messages": [{"role": "user", "content": "Trace me"}]},
        headers={**auth("payments"), "x-request-id": "o9",
                 "traceparent": caller})
    tid = r.headers["traceparent"].split("-")[1]
    spans = c.get(f"/admin/traces/{tid}", headers=auth("admin")).json()
    show("trace", tid[:12], "... continued from the caller's span",
          spans["spans"][0]["parent_id"])
    for s in spans["spans"]:
        extra = s["attrs"].get("outcome") or s["attrs"].get(
            "gen_ai.request.model")
        show(f"  {s['name']:<16} {s['ms']:>7.1f} ms  {extra}")
    text = c.get("/metrics").text.splitlines()
    want = ('gateway_requests_total{model="chat-large",status="200",'
            'team="payments"}', 'gateway_cost_usd_total{team="search"}',
            'gateway_provider_attempts_total{outcome="error",'
            'provider="flaky-cheap"}',
            'gateway_request_seconds_bucket{model="chat-small",le="0.25"}')
    show("metrics:")
    for line in text:
        if line.startswith(want):
            show("  ", line)


def lab5():
    gw, clock, c = setup()
    show("== Lab 5: prompt registry, eval gate, canary ==")
    show("\n".join(gw.prompts.summary("refund-reply")))
    adm = auth("admin")
    r = c.post("/admin/prompts/refund-reply/canary?version=2&percent=20",
               headers=adm)
    show("canary v2 ->", r.status_code, r.json()["error"]["message"])
    r = c.post("/admin/prompts/refund-reply/canary?version=3&percent=30",
               headers=adm)
    show("canary v3 ->", r.status_code, r.json())
    seen = {}
    rolled_at = None
    for i in range(150):
        clock.advance(0.2)
        r = c.post("/v1/chat/completions", json={
            "model": "chat-small", "user": f"cust-{i:03d}",
            "prompt": {"id": "refund-reply",
                       "variables": {"tone": "plain"}},
            "messages": [{"role": "user", "content": "Refund status?"}]},
            headers={**auth("payments"), "x-request-id": f"pr{i:03d}"})
        v = gw.requests.all()[-1].get("prompt", "?")
        seen[v] = seen.get(v, 0) + 1
        if rolled_at is None and gw.prompts.get(
                "refund-reply").in_stage("canary") is None:
            rolled_at = i + 1
    show("requests by version:", dict(sorted(seen.items())))
    show("canary rolled back after request", rolled_at)
    show("\n".join(gw.prompts.summary("refund-reply")))
    for e in gw.prompts.get("refund-reply").versions[3].events:
        show("  v3:", e)


def lab6():
    import yaml
    show("== Lab 6: operate ==")
    docker = (HERE / "Dockerfile").read_text()
    docs = []
    for f in sorted((HERE / "k8s").glob("*.yaml")):
        docs += [d for d in yaml.safe_load_all(f.read_text()) if d]
    kinds = sorted({d["kind"] for d in docs})
    dep = next(d for d in docs if d["kind"] == "Deployment")
    pod = dep["spec"]["template"]["spec"]
    ctr = pod["containers"][0]
    hpa = next(d for d in docs if d["kind"] == "HorizontalPodAutoscaler")
    checks = {
        "multi-stage build": docker.count("FROM ") >= 2,
        "runs as non-root": "USER 10001" in docker
        and pod["securityContext"]["runAsNonRoot"],
        "read-only root fs": ctr["securityContext"][
            "readOnlyRootFilesystem"],
        "probes set": all(k in ctr for k in (
            "livenessProbe", "readinessProbe", "startupProbe")),
        "cpu and memory limits": bool(ctr["resources"]["limits"]),
        "keys from a Secret": any("secretKeyRef" in e.get("valueFrom", {})
                                  for e in ctr["env"]),
        "HPA 2..10 on CPU": hpa["spec"]["minReplicas"] == 2
        and hpa["spec"]["maxReplicas"] == 10,
    }
    show("kinds:", ", ".join(kinds))
    for name, ok in checks.items():
        show(f"  [{'ok' if ok else 'FAIL'}] {name}")
    gw, clock, c = setup()
    traffic(gw, clock, c, 150)
    saved = {n: gw.providers[n].cfg for n in ("flaky-cheap", "fast-small")}
    for n, cfg in saved.items():          # both small providers down
        gw.providers[n].cfg = dataclasses.replace(cfg, failure_pct=100)
    codes = [ask(c, "search", rid=f"down{i}").status_code
             for i in range(3)]
    for n, cfg in saved.items():
        gw.providers[n].cfg = cfg
    clock.advance(31)                     # breakers can close again
    traffic(gw, clock, c, 147, start=150)
    slo = slo_report(gw.requests.all())
    bad = round((1 - slo["availability"]) * slo["requests"])
    show("short outage of both small providers ->", codes)
    show(f"SLO check on {slo['requests']} requests: {bad} gateway "
          f"errors, availability {slo['availability']:.2%}, "
          f"error budget left {slo['error_budget_left']:.0%}")
    per_month = 30 * 24 * 60 * (1 - 0.995)
    show(f"99.5% over 30 days allows {per_month:.0f} bad minutes")


LABS = {1: lab1, 2: lab2, 3: lab3, 4: lab4, 5: lab5, 6: lab6}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--lab", type=int, choices=sorted(LABS))
    args = p.parse_args()
    for n in ([args.lab] if args.lab else LABS):
        if n != (args.lab or 1):
            show()
        LABS[n]()


if __name__ == "__main__":
    main()
