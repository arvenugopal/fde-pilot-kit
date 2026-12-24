"""The gateway: one OpenAI-style endpoint in front of every provider.

Run it (from the repo root):
    uvicorn --app-dir handbook/labs/31d-llmops-platform \
        --factory service.app:create_app_from_env --port 8080
"""

from __future__ import annotations

import hashlib
import hmac
import time
import uuid

from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field

from . import providers as prov
from .cache import TTLCache, cache_key
from .clock import RealClock
from .config import Settings
from .observability import (
    CONTENT_TYPE,
    Metrics,
    RequestLog,
    Tracer,
    cost_report,
    get_logger,
    slo_report,
    traceparent,
)
from .policy import Ledger, RateLimiter, mask_pii
from .registry import PromptError, PromptRegistry
from .resilience import AllFailed, Router


class Message(BaseModel):
    role: str = Field(pattern="^(system|user|assistant)$")
    content: str


class PromptRef(BaseModel):
    id: str = Field(min_length=1, max_length=100)
    variables: dict[str, str] = Field(default_factory=dict)


class ChatRequest(BaseModel):
    model: str = Field(min_length=1, max_length=100)
    messages: list[Message] = Field(min_length=1, max_length=100)
    temperature: float | None = Field(default=None, ge=0, le=2)
    max_tokens: int = Field(default=256, ge=1, le=8192)
    user: str | None = Field(default=None, max_length=200)
    prompt: PromptRef | None = None       # our extension field


class GatewayError(Exception):
    def __init__(self, status: int, code: str, message: str,
                 headers: dict | None = None):
        super().__init__(message)
        self.status, self.code, self.headers = status, code, headers or {}


class Gateway:
    """All the logic, with no web framework in it. Easy to test."""

    def __init__(self, settings: Settings, clock=None, prompts=None,
                 trace_seed: int | None = None):
        self.s = settings
        self.clock = clock or RealClock()
        self.log = get_logger("gateway", settings.log_level)
        self.metrics = Metrics()
        self.tracer = Tracer(self.clock, seed=trace_seed)
        self.requests = RequestLog()
        self.limiter = RateLimiter(self.clock)
        self.ledger = Ledger(self.clock)
        self.cache = TTLCache(settings.cache_max_entries,
                              settings.cache_ttl_s, self.clock)
        self.providers = {n: prov.build(p, self.clock)
                          for n, p in settings.providers.items()}
        self.router = Router(settings, self.providers, self.clock,
                             self.tracer)
        self.prompts = prompts or PromptRegistry()
        self._describe()

    def _describe(self):
        m = self.metrics
        m.describe("gateway_requests_total", "counter",
                   "Requests by team, model and status")
        m.describe("gateway_request_seconds", "histogram",
                   "Time inside the gateway, by model")
        m.describe("gateway_tokens_total", "counter",
                   "Tokens by team and direction")
        m.describe("gateway_cost_usd_total", "counter",
                   "Money spent by team (invented prices)")
        m.describe("gateway_provider_attempts_total", "counter",
                   "Provider calls by provider and outcome")
        m.describe("gateway_cache_total", "counter", "Cache hit or miss")
        m.describe("gateway_pii_masked_total", "counter",
                   "Personal data masked on input, by kind")
        m.describe("gateway_budget_used_ratio", "gauge",
                   "Share of the daily budget used, by team")
        m.describe("gateway_circuit_open", "gauge",
                   "1 if the breaker of a provider is open")
        m.describe("gateway_prompt_requests_total", "counter",
                   "Requests by prompt version and outcome")

    # -- auth ----------------------------------------------------------
    def team_for(self, authorization: str | None):
        if not authorization or not authorization.startswith("Bearer "):
            return None
        digest = hashlib.sha256(
            authorization[7:].strip().encode()).hexdigest()
        return self.s.team_by_key_hash(digest)

    def is_admin(self, authorization: str | None) -> bool:
        if not authorization or not authorization.startswith("Bearer "):
            return False
        digest = hashlib.sha256(
            authorization[7:].strip().encode()).hexdigest()
        return hmac.compare_digest(digest, self.s.admin_key_sha256)

    # -- the request path ----------------------------------------------
    # [region flow]
    def chat(self, team, req: ChatRequest, rid: str, tp: str | None):
        start = self.clock.now()
        root = self.tracer.span("gateway.request",
                                self.tracer.start_trace(tp),
                                {"team": team.name,
                                 "gen_ai.request.model": req.model})
        row = {"request_id": rid, "trace_id": root.trace_id,
               "team": team.name, "model": req.model, "status": 500}
        try:
            with root:
                body, headers = self._chat(team, req, rid, root, row)
            row["status"] = 200
            return body, {**headers, "traceparent": traceparent(root)}
        except GatewayError as err:
            row["status"], row["error"] = err.status, err.code
            root.attrs["error"] = err.code
            err.headers["traceparent"] = traceparent(root)
            raise
        finally:
            row["latency_ms"] = round((self.clock.now() - start) * 1000, 1)
            self._finish(team, req, row)

    def _chat(self, team, req, rid, root, row):
        messages = [m.model_dump() for m in req.messages]
        size = sum(len(m["content"]) for m in messages)
        if size > self.s.max_body_chars:
            raise GatewayError(413, "too_large", "messages too long")
        version = None
        if req.prompt:                       # 1. which release?
            version = self._prompt(req, rid, messages)
            row["prompt"] = f"{req.prompt.id}@v{version.version}"
            model = version.model
        else:
            model = req.model
        if model not in team.models:         # 2. allowed?
            raise GatewayError(403, "model_not_allowed",
                               f"team {team.name} may not use {model}")
        route = self.s.routes[model]
        ok, wait = self.limiter.take(team)   # 3. rate limit
        if not ok:
            raise GatewayError(429, "rate_limited", "too many requests",
                               {"Retry-After": str(max(1, round(wait)))})
        masked = 0                           # 4. mask personal data
        for m in messages:
            m["content"], found = mask_pii(m["content"])
            masked += sum(found.values())
            for kind, n in found.items():
                self.metrics.inc("gateway_pii_masked_total", n, kind=kind)
        row["pii_masked"] = masked
        est_in = sum(prov.estimate_tokens(m["content"]) for m in messages)
        worst = max(self.s.providers[p].usd_in + self.s.providers[p].usd_out
                    for p in route.chain)
        est_usd = (est_in + req.max_tokens) * worst / 1_000_000
        problem = self.ledger.check(team, est_in + req.max_tokens, est_usd)
        if problem:                          # 5. quota and budget
            raise GatewayError(429, problem[0], problem[1])
        key = None
        if req.temperature == 0:             # 6. cache, same team only
            key = cache_key(team.name, model, messages, 0, req.max_tokens)
            hit = self.cache.get(key)
            self.metrics.inc("gateway_cache_total",
                             result="hit" if hit else "miss")
            if hit:
                row.update(cache="hit", provider=hit["provider"],
                           tokens_in=0, tokens_out=0, cost_usd=0.0)
                return self._response(rid, model, hit), {
                    "x-request-id": rid, "x-gateway-cache": "hit",
                    "x-gateway-provider": hit["provider"]}
        try:                                 # 7. route with fallback
            done, attempts = self.router.call(route, messages,
                                              req.max_tokens, rid, root)
        except AllFailed as exc:
            self._attempts(exc.attempts, row)
            self._prompt_outcome(req, version, False)
            if exc.all_timeouts:
                raise GatewayError(504, "upstream_timeout",
                                   "every provider timed out") from exc
            raise GatewayError(502, "upstream_failed",
                               "every provider failed") from exc
        self._attempts(attempts, row)
        self._prompt_outcome(req, version, True)
        self.ledger.record(team.name, done.tokens_in + done.tokens_out,
                           done.cost_usd)        # 8. pay for it
        result = {"text": done.text, "provider": done.provider,
                  "tokens_in": done.tokens_in, "tokens_out": done.tokens_out}
        if key:
            self.cache.put(key, result)
        row.update(cache="miss" if key else "off", provider=done.provider,
                   tokens_in=done.tokens_in, tokens_out=done.tokens_out,
                   cost_usd=done.cost_usd)
        root.attrs.update({"gen_ai.usage.input_tokens": done.tokens_in,
                           "gen_ai.usage.output_tokens": done.tokens_out})
        return self._response(rid, model, result), {
            "x-request-id": rid, "x-gateway-cache": row["cache"],
            "x-gateway-provider": done.provider,
            "x-gateway-cost-usd": f"{done.cost_usd:.8f}"}
    # [end flow]

    def _prompt(self, req, rid, messages):
        try:
            v = self.prompts.pick(req.prompt.id, req.user or rid)
            system = self.prompts.render(v, req.prompt.variables)
        except PromptError as exc:
            raise GatewayError(400, "bad_prompt", str(exc)) from exc
        messages.insert(0, {"role": "system", "content": system})
        return v

    def _prompt_outcome(self, req, version, ok: bool):
        if version is None:
            return
        self.metrics.inc("gateway_prompt_requests_total",
                         prompt=req.prompt.id,
                         version=str(version.version),
                         outcome="ok" if ok else "error")
        reason = self.prompts.record(req.prompt.id, version.version, ok)
        if reason:
            self.log.warning("canary rolled back", extra={"fields": {
                "prompt": req.prompt.id, "version": version.version,
                "reason": reason}})

    def _attempts(self, attempts, row):
        for a in attempts:
            self.metrics.inc("gateway_provider_attempts_total",
                             provider=a["provider"], outcome=a["outcome"])
        row["attempts"] = len(attempts)
        row["fallback"] = len({a["provider"] for a in attempts}) > 1
        for name, br in self.router.breakers.items():
            self.metrics.set("gateway_circuit_open",
                             1 if br.state == "open" else 0, provider=name)

    def _response(self, rid, model, result):
        return {"id": f"chatcmpl-{rid}", "object": "chat.completion",
                "created": int(time.time()), "model": model,
                "choices": [{"index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant",
                                         "content": result["text"]}}],
                "usage": {"prompt_tokens": result["tokens_in"],
                          "completion_tokens": result["tokens_out"],
                          "total_tokens": result["tokens_in"]
                          + result["tokens_out"]}}

    def _finish(self, team, req, row):
        m = self.metrics
        m.inc("gateway_requests_total", team=team.name, model=req.model,
              status=str(row["status"]))
        m.observe("gateway_request_seconds", row["latency_ms"] / 1000,
                  model=req.model)
        if row.get("tokens_in") is not None:
            m.inc("gateway_tokens_total", row["tokens_in"],
                  team=team.name, direction="in")
            m.inc("gateway_tokens_total", row["tokens_out"],
                  team=team.name, direction="out")
            m.inc("gateway_cost_usd_total", row["cost_usd"],
                  team=team.name)
        use = self.ledger.usage(team)
        m.set("gateway_budget_used_ratio", round(use["usd_ratio"], 4),
              team=team.name)
        if self.s.log_prompts:               # masked text, never raw
            row["prompt_text"] = " | ".join(
                mask_pii(x.content)[0] for x in req.messages)[:500]
        self.requests.add(row)
        self.log.info("request", extra={"fields": row})

    def run_for_eval(self, model, messages, tries: int = 3) -> str:
        """Used by the eval gate: no team, no budget, a few tries."""
        route = self.s.routes[model]
        last = None
        for i in range(tries):
            try:
                rid = f"eval-{i}-{messages[-1]['content']}"
                done, _ = self.router.call(route, messages, 256, rid)
                return done.text
            except AllFailed as exc:
                last = exc
        raise last


def error(err: GatewayError) -> JSONResponse:
    kind = "invalid_request_error" if err.status < 500 else "api_error"
    return JSONResponse({"error": {"message": str(err), "type": kind,
                                   "code": err.code}},
                        status_code=err.status, headers=err.headers)


def create_app(settings: Settings, gateway: Gateway | None = None):
    gw = gateway or Gateway(settings)
    app = FastAPI(title="llm-gateway", version="1.0.0")
    app.state.gateway = gw
    denied = GatewayError(401, "unauthorised", "missing or wrong API key")

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}

    @app.get("/readyz")
    def readyz():
        """Ready means OUR config loaded. Do not check the providers:
        if they are down, taking every pod out makes it worse."""
        return {"status": "ready", "teams": len(gw.s.teams),
                "routes": sorted(gw.s.routes),
                "breakers": {n: b.state for n, b in
                             sorted(gw.router.breakers.items())}}

    @app.get("/metrics")
    def metrics():
        return PlainTextResponse(gw.metrics.render(),
                                 media_type=CONTENT_TYPE)

    @app.get("/v1/models")
    def models(authorization: str | None = Header(None)):
        team = gw.team_for(authorization)
        if team is None:
            return error(denied)
        return {"object": "list", "data": [
            {"id": m, "object": "model", "owned_by": "gateway"}
            for m in sorted(team.models)]}

    @app.post("/v1/chat/completions")
    def chat(req: ChatRequest, request: Request,
             authorization: str | None = Header(None)):
        team = gw.team_for(authorization)
        if team is None:
            return error(denied)
        rid = request.headers.get("x-request-id") or uuid.uuid4().hex
        try:
            body, headers = gw.chat(team, req, rid,
                                    request.headers.get("traceparent"))
        except GatewayError as err:
            err.headers.setdefault("x-request-id", rid)
            return error(err)
        return JSONResponse(body, headers=headers)

    def admin(authorization):
        if not gw.is_admin(authorization):
            raise GatewayError(401, "unauthorised", "admin key needed")

    @app.get("/admin/report")
    def report(authorization: str | None = Header(None)):
        try:
            admin(authorization)
        except GatewayError as err:
            return error(err)
        rows = gw.requests.all()
        return {"teams": cost_report(rows), "slo": slo_report(rows),
                "usage": {t.name: gw.ledger.usage(t)
                          for t in gw.s.teams.values()}}

    @app.get("/admin/traces/{trace_id}")
    def trace(trace_id: str, authorization: str | None = Header(None)):
        try:
            admin(authorization)
        except GatewayError as err:
            return error(err)
        spans = gw.tracer.get(trace_id)
        if not spans:
            return error(GatewayError(404, "not_found", "no such trace"))
        return {"trace_id": trace_id, "spans": spans}

    @app.get("/admin/prompts/{pid}")
    def prompt(pid: str, authorization: str | None = Header(None)):
        try:
            admin(authorization)
            return {"summary": gw.prompts.summary(pid)}
        except GatewayError as err:
            return error(err)
        except PromptError as exc:
            return error(GatewayError(404, "not_found", str(exc)))

    @app.post("/admin/prompts/{pid}/canary")
    def canary(pid: str, version: int, percent: int = 10,
               authorization: str | None = Header(None)):
        try:
            admin(authorization)
            if not 1 <= percent <= 50:
                raise GatewayError(400, "bad_percent", "use 1..50")
            ok, score = gw.prompts.start_canary(pid, version, percent,
                                                gw.run_for_eval)
        except GatewayError as err:
            return error(err)
        except (PromptError, KeyError) as exc:
            return error(GatewayError(404, "not_found", str(exc)))
        if not ok:
            return error(GatewayError(
                409, "eval_failed", f"eval score {score:.2f} too low"))
        return {"canary": version, "percent": percent, "eval": score}

    @app.post("/admin/prompts/{pid}/promote")
    def promote(pid: str, authorization: str | None = Header(None)):
        try:
            admin(authorization)
            return {"production": gw.prompts.promote(pid)}
        except GatewayError as err:
            return error(err)
        except PromptError as exc:
            return error(GatewayError(409, "cannot_promote", str(exc)))

    return app


def create_app_from_env() -> FastAPI:
    return create_app(Settings.from_env())
