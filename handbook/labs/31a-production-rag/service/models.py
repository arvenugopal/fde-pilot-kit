"""The model behind the service: a fake one by default, Ollama if set.

Both have the same method: generate(prompt) -> text.
"""

from __future__ import annotations

import json
import random
import re
import time
import urllib.error
import urllib.request

from .retrieve import tokens

NOT_FOUND = "NOT FOUND"


class ModelError(RuntimeError):
    pass


class FakeModel:
    """Reads the prompt like a model would and answers by extraction.

    It finds the source sentence that shares the most words with the
    question and cites it. It never invents text, so the tests are
    exact. It is a stand-in, not a model.
    """

    name = "fake-extractive-1"

    def __init__(self, min_overlap: float = 0.6) -> None:
        self.min_overlap = min_overlap
        self.calls = 0

    def generate(self, prompt: str) -> str:
        self.calls += 1
        question = re.search(r"^Question: (.*)$", prompt, re.M)
        sources = re.findall(r"^\[(\d+)\] (.*)$", prompt, re.M)
        q = set(tokens(question.group(1) if question else ""))
        best = (0.0, "", "")
        for n, text in sources:
            body = text.split(": ", 1)[-1]
            for sentence in re.split(r"(?<=[.!?])\s+", body):
                overlap = len(q & set(tokens(sentence))) / max(len(q), 1)
                if overlap > best[0]:
                    best = (overlap, sentence.strip(), n)
        if best[0] < self.min_overlap:
            return NOT_FOUND
        return f"{best[1]} [{best[2]}]"


class OllamaModel:
    """Optional: a local model through Ollama's /api/chat endpoint."""

    def __init__(self, url: str, model: str, timeout_s: float,
                 attempts: int = 3) -> None:
        self.url = url.rstrip("/") + "/api/chat"
        self.model, self.timeout_s = model, timeout_s
        self.attempts = attempts
        self.name = f"ollama:{model}"

    def _once(self, prompt: str) -> str:
        body = json.dumps({
            "model": self.model, "stream": False,
            "options": {"temperature": 0, "seed": 7},
            "messages": [{"role": "user", "content": prompt}],
        }).encode()
        req = urllib.request.Request(
            self.url, data=body,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
            return json.loads(resp.read())["message"]["content"].strip()

    def generate(self, prompt: str) -> str:
        return with_retries(lambda: self._once(prompt), self.attempts)


# [region retry]
def with_retries(call, attempts: int = 3, base_s: float = 0.2,
                 cap_s: float = 2.0, sleep=time.sleep,
                 rng: random.Random | None = None):
    """Retry on network errors with exponential backoff and full jitter."""
    rng = rng or random.Random(0)
    for attempt in range(attempts):
        try:
            return call()
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            if attempt == attempts - 1:
                raise ModelError(f"model call failed: {err}") from err
            sleep(rng.uniform(0, min(cap_s, base_s * 2 ** attempt)))
    raise ModelError("no attempts")
# [end retry]
