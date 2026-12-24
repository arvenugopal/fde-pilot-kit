"""Lab 3: build the prompt, call the model, check the citations."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import jinja2

from .models import NOT_FOUND
from .retrieve import Hit

PROMPT_DIR = Path(__file__).resolve().parent / "prompts"
PROMPT_VERSION = "answer-v1"
REFUSAL = "I could not find this in the documents you may read."

_env = jinja2.Environment(
    loader=jinja2.FileSystemLoader(PROMPT_DIR),
    undefined=jinja2.StrictUndefined, autoescape=False,
    keep_trailing_newline=True)


def render_prompt(question: str, hits: list[Hit],
                  version: str = PROMPT_VERSION) -> str:
    template = _env.get_template(f"{version}.j2")
    return template.render(question=question,
                           sources=[h.chunk for h in hits])


# [region citations]
def check_citations(answer: str, n_sources: int) -> tuple[bool, list[int]]:
    """Every sentence needs a [n], and every n must be a real source."""
    # Split after . ! ? or ], but keep "text. [1]" as one sentence.
    parts = re.split(r"(?<=[.!?\]])\s+(?!\[)", answer.strip())
    sentences = [s for s in parts if s]
    cited: list[int] = []
    for sentence in sentences:
        numbers = [int(n) for n in re.findall(r"\[(\d+)\]", sentence)]
        if not numbers:
            return False, []
        if any(not 1 <= n <= n_sources for n in numbers):
            return False, []
        cited += [n for n in numbers if n not in cited]
    return bool(cited), cited
# [end citations]


@dataclass
class Answer:
    text: str
    refused: bool
    reason: str
    citations: list[dict] = field(default_factory=list)
    prompt_version: str = PROMPT_VERSION
    retrieved: list[str] = field(default_factory=list)


def answer_question(question: str, hits: list[Hit], model,
                    min_support: float) -> Answer:
    retrieved = [h.chunk.chunk_id for h in hits]
    # Refuse before the model call when the search found too little.
    if not hits or max(h.support for h in hits) < min_support:
        return Answer(REFUSAL, True, "low_support", retrieved=retrieved)
    prompt = render_prompt(question, hits)
    raw = model.generate(prompt).strip()
    if raw.startswith(NOT_FOUND):
        return Answer(REFUSAL, True, "model_not_found",
                      retrieved=retrieved)
    ok, cited = check_citations(raw, len(hits))
    if not ok:
        return Answer(REFUSAL, True, "citation_check_failed",
                      retrieved=retrieved)
    citations = [{"n": n, "chunk_id": hits[n - 1].chunk.chunk_id,
                  "doc_id": hits[n - 1].chunk.doc_id,
                  "title": hits[n - 1].chunk.title} for n in cited]
    return Answer(raw, False, "answered", citations, retrieved=retrieved)
