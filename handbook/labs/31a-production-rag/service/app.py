"""Lab 6: the HTTP API. Run: uvicorn --factory service.app:create_app"""

from __future__ import annotations

import hmac
import re
import time
import uuid

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel, ConfigDict, Field

from .config import Principal, Settings, hash_key
from .engine import RagService
from .logs import event, request_id
from .ratelimit import RateLimiter

RID = re.compile(r"^[A-Za-z0-9._-]{8,64}$")


class AskIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=3, max_length=4000)
    top_k: int | None = Field(default=None, ge=1, le=20)


class AskOut(BaseModel):
    answer: str
    refused: bool
    reason: str
    citations: list[dict]
    cached: bool
    prompt_version: str
    index_version: str
    model: str
    request_id: str


# [region create_app]
def create_app(settings: Settings | None = None, model=None,
               clock=time.monotonic) -> FastAPI:
    settings = settings or Settings.from_env()
    svc = RagService(settings, model)
    svc.reindex()
    limiter = RateLimiter(settings.rate_per_min, clock)
    app = FastAPI(title="Kelapa RAG service", version="1.0.0",
                  docs_url=None, redoc_url=None)
    app.state.svc = svc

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
        except Exception:                    # never leak a stack trace
            svc.log.exception("unhandled")
            response = JSONResponse({"detail": "internal error",
                                     "request_id": rid}, 500)
        seconds = time.perf_counter() - start
        response.headers["X-Request-ID"] = rid
        path = request.scope.get("route").path if request.scope.get(
            "route") else "unmatched"
        svc.m_requests.inc(path=path, status=response.status_code)
        svc.m_latency.observe(seconds)
        event(svc.log, "http", method=request.method, path=path,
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
                    svc.m_ratelimited.inc()
                    raise HTTPException(
                        429, "rate limit",
                        headers={"Retry-After": str(int(wait) + 1)})
                return who
        raise HTTPException(401, "missing or unknown API key")

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}             # the process is alive

    @app.get("/readyz")
    def readyz():
        if not svc.ready():                  # no index: take no traffic
            return JSONResponse({"status": "not ready"}, 503)
        return {"status": "ready", "index_version": svc.version,
                "chunks": len(svc.index.chunks)}

    @app.get("/metrics")
    def metrics():
        return PlainTextResponse(svc.metrics.render(),
                                 media_type="text/plain; version=0.0.4")

    @app.post("/ask", response_model=AskOut)
    def ask(body: AskIn, who: Principal = Depends(caller)):
        if len(body.question) > settings.max_question_chars:
            raise HTTPException(422, "question is too long")
        out = svc.ask(body.question, who, body.top_k)
        out.pop("retrieved", None)          # internal, kept in audit
        return AskOut(**out, request_id=request_id.get())

    @app.post("/admin/reindex")
    def reindex(who: Principal = Depends(caller)):
        if "admins" not in who.groups:
            raise HTTPException(403, "admins only")
        report = svc.reindex()
        svc.audit.write({"event": "reindex", "user": who.user,
                         **report.__dict__,
                         "index_version": svc.version})
        return {**report.__dict__, "index_version": svc.version}

    return app
# [end create_app]
