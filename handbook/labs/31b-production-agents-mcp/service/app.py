"""Lab 6: the HTTP API. Run: uvicorn --factory service.app:create_app"""

from __future__ import annotations

import hmac
import re
import time
import uuid

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel, ConfigDict, Field

from .agent import Agent, Limits
from .audit import AuditTrail, verify_chain
from .config import Principal, Settings, hash_key
from .logs import event, get_logger, request_id
from .metrics import Registry
from .planner import OllamaPlanner, ScriptedPlanner
from .policy import ApprovalError, ApprovalStore
from .ratelimit import RateLimiter
from .tools import Backend, Context

RID = re.compile(r"^[A-Za-z0-9._-]{8,64}$")
CONV = r"^[A-Za-z0-9._-]{4,64}$"


class ChatIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    message: str = Field(min_length=1, max_length=8000)
    conversation_id: str | None = Field(default=None, pattern=CONV)


class DecisionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decision: str = Field(pattern="^(approve|reject)$")
    reason: str = Field(default="", max_length=300)


def build_metrics() -> tuple[Registry, dict]:
    reg = Registry()
    m = {
        "requests": reg.counter("agent_requests_total",
                                "HTTP requests by path and status"),
        "latency": reg.histogram("agent_request_seconds",
                                 "HTTP request latency in seconds"),
        "runs": reg.counter("agent_runs_total", "Agent runs by end status"),
        "tool_calls": reg.counter("agent_tool_calls_total",
                                  "Tool executions by tool and outcome"),
        "blocked": reg.counter("agent_blocked_total",
                               "Tool calls refused by the policy"),
        "unknown_tool": reg.counter("agent_unknown_tool_total",
                                    "Calls to tools that do not exist"),
        "approvals": reg.counter("agent_approvals_total",
                                 "Approval decisions by result"),
        "rate_limited": reg.counter("agent_rate_limited_total",
                                    "Requests refused with 429"),
    }
    return reg, m


# [region create_app]
def create_app(settings: Settings | None = None, planner=None,
               backend=None, clock=time.monotonic) -> FastAPI:
    settings = settings or Settings.from_env()
    log = get_logger(settings.log_level)
    registry, m = build_metrics()
    if planner is None:
        planner = (OllamaPlanner(settings.ollama_url, settings.ollama_model)
                   if settings.model == "ollama" else ScriptedPlanner())
    agent = Agent(
        planner, backend or Backend.load(settings.data_dir),
        ApprovalStore(settings.approval_ttl_s),
        AuditTrail(settings.audit_path),
        Limits(settings.max_steps, settings.max_tool_calls,
               settings.max_tokens, settings.max_seconds),
        settings.tool_timeout_s, settings.tool_retries,
        settings.breaker_threshold, settings.breaker_reset_s,
        settings.seed, metrics=m)
    limiter = RateLimiter(settings.rate_per_min, clock)
    app = FastAPI(title="Tanjong helpdesk agent", version="1.0.0",
                  docs_url=None, redoc_url=None)
    app.state.agent = agent

    @app.middleware("http")
    async def frame(request: Request, call_next):
        rid = request.headers.get("x-request-id", "")
        rid = rid if RID.match(rid) else uuid.uuid4().hex
        token = request_id.set(rid)
        start = time.perf_counter()
        try:
            size = int(request.headers.get("content-length") or 0)
            if size > settings.max_body_bytes:
                response = JSONResponse({"detail": "body too large",
                                         "request_id": rid}, 413)
            else:
                response = await call_next(request)
        except Exception:
            log.exception("unhandled")
            response = JSONResponse({"detail": "internal error",
                                     "request_id": rid}, 500)
        seconds = time.perf_counter() - start
        route = request.scope.get("route")
        path = route.path if route else "unmatched"
        response.headers["X-Request-ID"] = rid
        m["requests"].inc(path=path, status=response.status_code)
        m["latency"].observe(seconds)
        event(log, "http", method=request.method, path=path,
              status=response.status_code,
              latency_ms=round(seconds * 1000, 2))
        request_id.reset(token)
        return response

    def caller(x_api_key: str = Header(default="")) -> Principal:
        digest = hash_key(x_api_key)
        for known, who in settings.api_keys.items():
            if hmac.compare_digest(known, digest):
                allowed, wait = limiter.allow(digest)
                if not allowed:
                    m["rate_limited"].inc()
                    raise HTTPException(429, "rate limit", headers={
                        "Retry-After": str(int(wait) + 1)})
                return who
        raise HTTPException(401, "missing or unknown API key")

    def lead(who: Principal = Depends(caller)) -> Principal:
        if who.role != "lead":
            raise HTTPException(403, "helpdesk leads only")
        return who

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}

    @app.get("/readyz")
    def readyz():
        open_tools = [n for n, b in agent.breakers.items()
                      if b.state == "open"]
        if len(open_tools) == len(agent.breakers):
            return JSONResponse({"status": "not ready",
                                 "open_breakers": open_tools}, 503)
        return {"status": "ready", "open_breakers": open_tools}

    @app.get("/metrics")
    def metrics():
        return PlainTextResponse(registry.render(),
                                 media_type="text/plain; version=0.0.4")

    @app.post("/chat")
    def chat(body: ChatIn, who: Principal = Depends(caller)):
        if len(body.message) > settings.max_message_chars:
            raise HTTPException(422, "message is too long")
        rid = request_id.get()
        conv = body.conversation_id or f"conv-{rid[:12]}"
        ctx = Context(who.user, who.role, conv, rid)
        result = agent.run(body.message, ctx)
        event(log, "run", user=who.user, role=who.role,
              status=result.status, steps=result.steps,
              tool_calls=result.tool_calls, tokens=result.tokens)
        return {"status": result.status, "answer": result.answer,
                "steps": result.steps, "tool_calls": result.tool_calls,
                "tokens": result.tokens, "approval_id": result.approval_id,
                "conversation_id": conv, "trace": result.trace,
                "request_id": rid}

    @app.get("/approvals")
    def approvals(who: Principal = Depends(lead)):
        return [{"id": a.id, "tool": a.tool, "args": a.args,
                 "requested_by": a.requested_by, "role": a.role,
                 "expires": round(a.expires)}
                for a in agent.approvals.pending()]

    @app.post("/approvals/{approval_id}")
    def decide(approval_id: str, body: DecisionIn,
               who: Principal = Depends(lead)):
        ctx = Context(who.user, who.role, "-", request_id.get())
        try:
            out = agent.decide(approval_id, ctx,
                               body.decision == "approve", body.reason)
        except ApprovalError as err:
            raise HTTPException(409, str(err)) from None
        m["approvals"].inc(status=out["status"])
        return out

    @app.get("/audit/verify")
    def audit_verify(who: Principal = Depends(lead)):
        bad = verify_chain(agent.audit.records)
        return {"ok": bad == -1, "records": len(agent.audit.records),
                "first_bad": bad}

    return app
# [end create_app]
