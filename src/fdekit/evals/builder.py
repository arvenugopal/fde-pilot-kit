"""Draft an eval set from the customer's documents.

Without a model it writes fill-in-the-blank items from sentences that carry a hard fact
(an amount, a limit, a deadline). With a model it writes natural questions. Either way
the output is a draft: every item is marked `review: pending` until someone from the
customer's side confirms it. A pilot's numbers are only as good as that review.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from ..config import Pilot
from ..llm import LLM, LLMUnavailable
from ..llm.base import parse_json
from ..text import chunk_document, load_documents, sentences

FACT = re.compile(
    r"(£|\$|€|RM|S\$)\s?\d[\d,]*(?:\.\d+)?|\b\d+(?:\.\d+)?\s?(%|per cent|weeks?|days?|months?|years?|hours?)\b",
    re.I,
)

PROMPT = """Write {n} questions a staff member would really ask that this passage answers.
For each, give the short exact fact that a correct answer must contain (an amount, limit, period or name,
copied from the passage). Reply as JSON: {{"items": [{{"question": "...", "must_include": "..."}}]}}

Passage ({title}):
{text}"""


def _cloze_items(pilot: Pilot, per_doc: int) -> list[dict]:
    d = pilot["data"]
    items = []
    for doc in load_documents(pilot.path(d["path"])):
        seen = 0
        for chunk in chunk_document(doc, d["chunk_size"], d["chunk_overlap"]):
            for s in sentences(chunk.text):
                m = FACT.search(s)
                if not m or len(s) < 40 or len(s) > 260 or s.startswith("|"):
                    continue
                fact = m.group(0).strip()
                blank = s[: m.start()] + "____" + s[m.end() :]
                items.append(
                    {
                        "id": f"gen-{doc.id[:40]}-{seen + 1}",
                        "type": "answer",
                        "question": f"{doc.title}: fill the blank. {blank}",
                        "must_include": [fact],
                        "source": doc.id,
                        "origin": "generated-cloze",
                        "review": "pending",
                    }
                )
                seen += 1
                if seen >= per_doc:
                    break
            if seen >= per_doc:
                break
    return items


def _model_items(pilot: Pilot, llm: LLM, per_doc: int) -> list[dict]:
    d = pilot["data"]
    items = []
    for doc in load_documents(pilot.path(d["path"])):
        chunks = chunk_document(doc, d["chunk_size"], d["chunk_overlap"])
        if not chunks:
            continue
        best = max(chunks, key=lambda c: len(FACT.findall(c.text)))
        comp = llm.complete(
            "You write evaluation questions for a document assistant.",
            [{"role": "user", "content": PROMPT.format(n=per_doc, title=doc.title, text=best.text)}],
            json_mode=True,
        )
        try:
            data = parse_json(comp.text)
        except ValueError:
            continue
        for k, it in enumerate((data.get("items") or [])[:per_doc], 1):
            fact = str(it.get("must_include", "")).strip()
            if not it.get("question") or not fact or fact.lower() not in best.text.lower():
                continue  # drop facts the model did not copy from the passage
            items.append(
                {
                    "id": f"gen-{doc.id[:40]}-{k}",
                    "type": "answer",
                    "question": it["question"],
                    "must_include": [fact],
                    "source": doc.id,
                    "origin": f"generated-{llm.label}",
                    "review": "pending",
                }
            )
    return items


def build(pilot: Pilot, llm: LLM | None = None, per_doc: int = 2) -> list[dict]:
    if pilot.app != "docqa":
        raise ValueError(
            "eval drafting from documents is for docqa pilots; write extractor/support/analyst items from real cases"
        )
    if llm is not None and not llm.is_baseline:
        try:
            llm.check()
            items = _model_items(pilot, llm, per_doc)
            if items:
                return items
        except LLMUnavailable:
            pass
    return _cloze_items(pilot, per_doc)


def write(items: list[dict], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    header = (
        "# Drafted by `fde evals draft`. Review every item with the customer's subject expert,\n"
        "# then set review: approved and move the good ones into golden.yaml.\n"
    )
    out.write_text(header + yaml.safe_dump({"items": items}, sort_keys=False, allow_unicode=True, width=120))
