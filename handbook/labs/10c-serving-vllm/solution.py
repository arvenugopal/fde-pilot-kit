"""Serving models: KV cache maths, batching and an OpenAI-style API.

Run the worked example:
    python3 handbook/labs/10c-serving-vllm/solution.py

Start the fake server on port 8000 (needs uvicorn, already in
requirements.txt):
    python3 handbook/labs/10c-serving-vllm/solution.py --serve

Call a real OpenAI-compatible server instead of the fake one, for
example vLLM on port 8000 or Ollama on port 11434:
    python3 handbook/labs/10c-serving-vllm/solution.py \
        --base-url http://localhost:11434 --model llama3.2:1b
"""
import argparse
import time

import httpx
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

GB = 1_000_000_000  # we use decimal gigabytes everywhere in this lab


# [region kv]
def kv_cache_bytes(layers, kv_heads, head_dim, tokens, batch,
                   bytes_per=2):
    """Bytes of KV cache for `batch` sequences of `tokens` tokens.

    Each layer stores one key and one value vector per KV head and
    per token. That is the 2 at the front.
    """
    return 2 * layers * kv_heads * head_dim * tokens * batch * bytes_per


def max_concurrent(gpu_gb, weights_gb, per_seq_bytes, reserve=0.1):
    """How many full-length sequences fit next to the weights."""
    free_gb = gpu_gb * (1 - reserve) - weights_gb
    if free_gb <= 0:
        return 0
    return int(free_gb * GB // per_seq_bytes)
# [end kv]


# [region batching]
def simulate_batching(requests, max_batch):
    """Compare static and continuous batching.

    `requests` is a list of output lengths (decode steps). One step
    makes one token for every running sequence.
    Static: take `max_batch` requests, wait until the longest is done.
    Continuous: a free slot is refilled at the next step.
    """
    useful = sum(requests)

    static_steps = 0
    for i in range(0, len(requests), max_batch):
        static_steps += max(requests[i:i + max_batch])

    waiting = list(requests)
    running = []
    cont_steps = 0
    while waiting or running:
        while waiting and len(running) < max_batch:
            running.append(waiting.pop(0))
        cont_steps += 1
        running = [left - 1 for left in running if left > 1]

    def util(steps):
        return round(useful / (steps * max_batch), 3)

    return {
        "static_steps": static_steps,
        "continuous_steps": cont_steps,
        "static_util": util(static_steps),
        "continuous_util": util(cont_steps),
    }
# [end batching]


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    model: str
    messages: list[Message]
    max_tokens: int = 64
    temperature: float = 0.0


def fake_generate(messages, max_tokens):
    """A deterministic stand-in for a model. It echoes the question."""
    question = messages[-1].content.strip()
    words = ("You asked: " + question).split()[:max_tokens]
    return " ".join(words)


# [region app]
def make_app(api_key=None, model_name="fake-8b"):
    """A tiny server with the same shape as vLLM's OpenAI API."""
    app = FastAPI()

    def check_key(authorization):
        if api_key and authorization != f"Bearer {api_key}":
            raise HTTPException(status_code=401, detail="bad api key")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/v1/models")
    def models(authorization: str | None = Header(default=None)):
        check_key(authorization)
        return {"object": "list",
                "data": [{"id": model_name, "object": "model"}]}

    @app.post("/v1/chat/completions")
    def chat(req: ChatRequest,
             authorization: str | None = Header(default=None)):
        check_key(authorization)
        if req.model != model_name:
            raise HTTPException(status_code=404,
                                detail=f"model {req.model} not found")
        text = fake_generate(req.messages, req.max_tokens)
        prompt_tokens = sum(len(m.content.split()) for m in req.messages)
        return {
            "id": "chatcmpl-fake-1",
            "object": "chat.completion",
            "model": model_name,
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant",
                                     "content": text}}],
            "usage": {"prompt_tokens": prompt_tokens,
                      "completion_tokens": len(text.split()),
                      "total_tokens": prompt_tokens
                      + len(text.split())},
        }

    return app
# [end app]


# [region client]
def client_chat(base_url_or_testclient, messages, model="fake-8b",
                api_key="none", timeout=30.0):
    """Send one chat request and return the answer text.

    Pass a base URL such as "http://localhost:8000" for a real server,
    or a FastAPI TestClient for the tests.
    """
    body = {"model": model, "messages": messages, "max_tokens": 64}
    headers = {"Authorization": f"Bearer {api_key}"}
    target = base_url_or_testclient
    if isinstance(target, str):
        url = target.rstrip("/") + "/v1/chat/completions"
        resp = httpx.post(url, json=body, headers=headers,
                          timeout=timeout)
    else:
        resp = target.post("/v1/chat/completions", json=body,
                           headers=headers)
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]
# [end client]


def report():
    # An 8B-class model: 32 layers, 8 KV heads, head size 128.
    per_token = kv_cache_bytes(32, 8, 128, tokens=1, batch=1)
    per_seq = kv_cache_bytes(32, 8, 128, tokens=8192, batch=1)
    print(f"KV cache per token: {per_token:,} bytes")
    print(f"KV cache per 8,192-token sequence: {per_seq / GB:.2f} GB")
    print(f"32 sequences of 8,192 tokens: "
          f"{kv_cache_bytes(32, 8, 128, 8192, 32) / GB:.1f} GB")
    for gpu, weights in [(24, 16.1), (80, 16.1)]:
        n = max_concurrent(gpu, weights, per_seq)
        print(f"{gpu} GB GPU, {weights} GB weights: "
              f"{n} sequences of 8,192 tokens")
    reqs = [12, 3, 3, 3, 10, 2, 2, 9]
    print("Output lengths:", reqs, "with 4 slots")
    for key, value in simulate_batching(reqs, 4).items():
        print(f"  {key}: {value}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--base-url")
    parser.add_argument("--model", default="fake-8b")
    parser.add_argument("--api-key", default="none")
    args = parser.parse_args()
    if args.serve:
        import uvicorn
        uvicorn.run(make_app(), host="127.0.0.1", port=8000)
    elif args.base_url:
        start = time.perf_counter()
        text = client_chat(args.base_url,
                           [{"role": "user", "content": "Say hello."}],
                           model=args.model, api_key=args.api_key)
        print(text)
        print(f"took {time.perf_counter() - start:.2f} s")
    else:
        report()


if __name__ == "__main__":
    main()
