"""Lab 6: serve the tuned model behind an OpenAI-style endpoint.

Run it (from the track folder):
    uvicorn --factory pipeline.serve:create_app_from_env --port 8080
"""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import threading
import time
import uuid
from collections import Counter

from fastapi import FastAPI, Header, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field

from .config import Settings
from .data import scrub_pii
from .evaluate import psi
from .logs import get_logger
from .metrics import CONTENT_TYPE, Metrics
from .models import user_text
from .registry import Registry, pick_route
from .train import load_model

ROUTE = {"production": "production", "staging": "canary"}


class Message(BaseModel):
    role: str = Field(pattern="^(system|user|assistant)$")
    content: str = Field(max_length=50_000)


class ChatRequest(BaseModel):
    model: str = Field(min_length=1, max_length=100)
    messages: list[Message] = Field(min_length=1, max_length=20)
    user: str | None = Field(default=None, max_length=200)
    temperature: float | None = Field(default=None, ge=0, le=2)
    max_tokens: int | None = Field(default=None, ge=1, le=4096)


def error(status: int, message: str, code: str, headers=None):
    body = {"error": {"message": message, "type": "invalid_request_error"
                      if status < 500 else "server_error", "code": code}}
    return JSONResponse(body, status_code=status, headers=headers)


class ModelSet:
    """Production and staging models, loaded and checked together."""

    def __init__(self, registry_path, model_root=None):
        reg = Registry(registry_path)
        self.canary_percent = reg.data["canary_percent"]
        self.models, self.meta = {}, {}
        for stage in ("production", "staging"):
            entry = reg.in_stage(stage)
            if entry is None:
                continue
            folder = reg.folder(entry, model_root)
            manifest = (folder / "manifest.json").read_bytes()
            if hashlib.sha256(manifest).hexdigest() != \
                    entry["manifest_sha256"]:
                raise ValueError(f"{entry['version']}: manifest changed")
            self.models[stage] = load_model(folder, entry["version"])
            self.meta[stage] = json.loads(manifest)
        if "production" not in self.models:
            raise ValueError("registry has no production version")

    def version(self, stage: str) -> str:
        return self.models[stage].name


def create_app(settings: Settings) -> FastAPI:
    log = get_logger("ticket", settings.log_level)
    metrics = Metrics()
    metrics.describe("ticket_requests_total", "counter",
                     "Requests by route, version and status")
    metrics.describe("ticket_request_seconds", "histogram",
                     "Time to answer one request")
    metrics.describe("ticket_predictions_total", "counter",
                     "Predicted category by version")
    metrics.describe("ticket_pii_masked_total", "counter",
                     "Personal data masked on input, by kind")
    metrics.describe("ticket_model_info", "gauge",
                     "Loaded model versions, value is always 1")
    app = FastAPI(title="ticket-tagger", version="1.0.0")
    state = {"models": None, "live": Counter()}
    lock = threading.Lock()

    def load():
        models = ModelSet(settings.registry_path, settings.model_root)
        with lock:
            state["models"] = models
        for stage in models.models:
            metrics.set("ticket_model_info", 1, stage=stage,
                        version=models.version(stage))
        return models

    try:
        load()
    except Exception as exc:                    # start, but not ready
        log.error("model load failed", extra={"fields": {
            "error": str(exc)}})

    def authorised(header: str | None) -> bool:
        if not header or not header.startswith("Bearer "):
            return False
        digest = hashlib.sha256(header[7:].strip().encode()).hexdigest()
        return any(hmac.compare_digest(digest, k)
                   for k in settings.api_key_sha256)

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}

    @app.get("/readyz")
    def readyz():
        models = state["models"]
        if models is None:
            return error(503, "no model loaded", "not_ready")
        return {"status": "ready",
                "production": models.version("production"),
                "staging": models.version("staging")
                if "staging" in models.models else None,
                "canary_percent": models.canary_percent}

    @app.get("/metrics")
    def prom():
        return PlainTextResponse(metrics.render(), media_type=CONTENT_TYPE)

    @app.get("/v1/models")
    def list_models(authorization: str | None = Header(None)):
        if not authorised(authorization):
            return error(401, "missing or wrong API key", "unauthorised")
        models = state["models"]
        names = [settings.model_name] + [
            f"{settings.model_name}@{models.version(s)}"
            for s in models.models] if models else []
        return {"object": "list", "data": [
            {"id": n, "object": "model", "owned_by": "bank-ml"}
            for n in names]}

    # [region chat]
    @app.post("/v1/chat/completions")
    async def chat(req: ChatRequest, request: Request,
                   authorization: str | None = Header(None)):
        rid = request.headers.get("x-request-id") or uuid.uuid4().hex
        start = time.perf_counter()
        if not authorised(authorization):
            return error(401, "missing or wrong API key", "unauthorised")
        models = state["models"]
        if models is None:
            return error(503, "no model loaded", "not_ready")
        stage = route_for(req, models, rid)
        if stage is None:
            return error(404, f"unknown model {req.model}",
                         "model_not_found")
        text = user_text([m.model_dump() for m in req.messages])
        if not text.strip():
            return error(422, "no user message", "empty_input")
        if len(text) > settings.max_input_chars:
            return error(413, "message too long", "input_too_long")
        clean, found = scrub_pii(text)      # same cleaning as training
        model = models.models[stage]
        try:
            content = await asyncio.wait_for(run_in_threadpool(
                model.complete, [{"role": "user", "content": clean}]),
                timeout=settings.timeout_s)
        except asyncio.TimeoutError:
            finish(rid, stage, model.name, 504, start, found, None)
            return error(504, "model timed out", "timeout")
        ticket = json.loads(content)
        finish(rid, stage, model.name, 200, start, found, ticket)
        words = len(clean.split())
        body = {
            "id": f"chatcmpl-{rid}", "object": "chat.completion",
            "created": int(time.time()),
            "model": f"{settings.model_name}@{model.name}",
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant",
                                     "content": content}}],
            "usage": {"prompt_tokens": words, "completion_tokens": 12,
                      "total_tokens": words + 12},
        }
        return JSONResponse(body, headers={
            "x-request-id": rid, "x-model-version": model.name,
            "x-route": ROUTE[stage]})
    # [end chat]

    def route_for(req: ChatRequest, models: ModelSet, rid: str):
        base = settings.model_name
        if req.model == base:
            if "staging" not in models.models:
                return "production"
            route = pick_route(req.user or rid, models.canary_percent)
            return "staging" if route == "canary" else "production"
        for stage in models.models:
            if req.model == f"{base}@{models.version(stage)}":
                return stage
        return None

    def finish(rid, stage, version, status, start, found, ticket):
        seconds = time.perf_counter() - start
        metrics.inc("ticket_requests_total", route=ROUTE[stage],
                    version=version, status=str(status))
        metrics.observe("ticket_request_seconds", seconds,
                        route=ROUTE[stage])
        for kind, n in found.items():
            if n:
                metrics.inc("ticket_pii_masked_total", n, kind=kind)
        if ticket:
            metrics.inc("ticket_predictions_total", version=version,
                        category=ticket["category"])
            with lock:
                state["live"][ticket["category"]] += 1
        log.info("request", extra={"fields": {
            "request_id": rid, "route": ROUTE[stage], "version": version,
            "status": status, "latency_ms": round(seconds * 1000, 2),
            "pii_masked": sum(found.values()),
            "category": ticket["category"] if ticket else None}})

    @app.post("/admin/reload")
    def reload(authorization: str | None = Header(None)):
        if not authorised(authorization):
            return error(401, "missing or wrong API key", "unauthorised")
        try:
            models = load()
        except Exception as exc:      # keep serving the old models
            log.error("reload failed", extra={"fields": {
                "error": str(exc)}})
            return error(409, f"reload refused: {exc}", "reload_failed")
        return {"production": models.version("production"),
                "canary_percent": models.canary_percent}

    @app.get("/admin/drift")
    def drift(authorization: str | None = Header(None)):
        if not authorised(authorization):
            return error(401, "missing or wrong API key", "unauthorised")
        models = state["models"]
        expected = models.meta["production"].get("train_categories", {})
        live = dict(state["live"])
        value = psi(expected, live) if live else 0.0
        status = ("stable" if value < 0.1 else
                  "watch" if value < 0.25 else "act")
        return {"psi": round(value, 4), "status": status,
                "live_counts": live, "requests": sum(live.values())}

    return app


def create_app_from_env() -> FastAPI:
    return create_app(Settings.from_env())
