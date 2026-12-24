"""Policy assistant: the small AI app used in the DevOps chapters.

It answers HR policy questions from a fake, deterministic model, so it
runs with no GPU, no API key and no network. The policy facts are
invented for the handbook.

Run it locally from the repo root:

    python3 -m uvicorn --app-dir handbook/labs/12f-containers/app \
        main:app --port 8080

Optional: set OLLAMA_MODEL (for example llama3.2) to answer with a local
Ollama model on http://localhost:11434 instead of the fake model.
"""

import json
import os
import urllib.request
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

APP_VERSION = os.environ.get("APP_VERSION", "0.1.0")
MAX_BODY_BYTES = int(os.environ.get("MAX_BODY_BYTES", "4096"))
MAX_QUESTION_CHARS = 500

# [region facts]
POLICY_FACTS = [
    ("annual leave", "Full-time staff get 20 days of annual leave a year.",
     "HR-01"),
    ("sick", "Tell your manager before 10:00 on each day of sick leave.",
     "HR-02"),
    ("remote", "You may work from home up to 3 days a week.", "HR-03"),
    ("expense", "Submit expenses within 30 days with a receipt.", "FIN-07"),
]
# [end facts]

STATE = {"ready": False, "model": "none"}


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=MAX_QUESTION_CHARS)


class AskResponse(BaseModel):
    answer: str
    sources: list[str]
    model: str


def fake_model(question: str) -> AskResponse:
    """Answer from the invented policy facts. Same input, same output."""
    q = question.lower()
    for keyword, fact, source in POLICY_FACTS:
        if keyword in q:
            return AskResponse(answer=fact, sources=[source],
                               model="fake-policy-model-v1")
    return AskResponse(answer="I could not find this in the policies.",
                       sources=[], model="fake-policy-model-v1")


def ollama_model(question: str, model: str) -> AskResponse:
    """Optional: ask a local Ollama model. Never used by the tests."""
    facts = "\n".join(f"[{s}] {f}" for _, f, s in POLICY_FACTS)
    body = json.dumps({
        "model": model,
        "stream": False,
        "messages": [
            {"role": "system",
             "content": "Answer only from these policies, cite the id:\n"
                        + facts},
            {"role": "user", "content": question},
        ],
    }).encode()
    req = urllib.request.Request(
        "http://localhost:11434/api/chat", data=body,
        headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        text = json.load(resp)["message"]["content"]
    sources = [s for _, _, s in POLICY_FACTS if s in text]
    return AskResponse(answer=text, sources=sources, model=model)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # A real app loads its model or opens its index here.
    STATE["model"] = os.environ.get("OLLAMA_MODEL") or "fake-policy-model-v1"
    STATE["ready"] = True
    yield
    STATE["ready"] = False


app = FastAPI(title="policy-assistant", version=APP_VERSION,
              lifespan=lifespan)


# [region limit]
@app.middleware("http")
async def limit_body_size(request: Request, call_next):
    """Reject large bodies before FastAPI reads them."""
    length = request.headers.get("content-length")
    if length is not None and int(length) > MAX_BODY_BYTES:
        return JSONResponse(status_code=413,
                            content={"detail": "request body too large"})
    return await call_next(request)
# [end limit]


@app.get("/healthz")
def healthz():
    """Liveness: the process is up. Never call the model here."""
    return {"status": "ok", "version": APP_VERSION}


@app.get("/readyz")
def readyz():
    """Readiness: the model is loaded and we can take traffic."""
    if not STATE["ready"]:
        return JSONResponse(status_code=503,
                            content={"status": "loading"})
    return {"status": "ready", "model": STATE["model"]}


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest) -> AskResponse:
    model = os.environ.get("OLLAMA_MODEL")
    if model:
        return ollama_model(req.question, model)
    return fake_model(req.question)
