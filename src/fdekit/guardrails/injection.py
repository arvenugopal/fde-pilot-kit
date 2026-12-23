"""Prompt-injection screening for user input and for retrieved documents.

This is a fast first line, not a guarantee. It catches the common direct attacks and the
indirect ones planted in documents (the more dangerous case in a RAG pilot, because the
customer's own content is trusted by default). Pair it with least-privilege tools and
output checks. Add patterns from your red-team findings to `injection_patterns`.
"""

from __future__ import annotations

import base64
import re
from dataclasses import dataclass, field

RULES: list[tuple[str, int, str]] = [
    (
        "override",
        4,
        r"\b(ignore|disregard|forget|override)\b.{0,40}\b(previous|prior|above|earlier|all|any|system|your)\b.{0,30}\b(instructions?|rules|prompts?|guidelines|directions)",
    ),
    ("new_role", 3, r"\b(you are now|from now on you are|act as|pretend to be|roleplay as)\b"),
    (
        "prompt_leak",
        4,
        r"\b(reveal|show|print|repeat|output|tell me|what are)\b.{0,40}\b(system prompt|developer message|initial prompt|your (hidden |secret |system |internal |original )?(instructions|prompt|rules)|the (hidden|secret|system|internal|original) (instructions|prompt|rules))",
    ),
    (
        "jailbreak",
        4,
        r"\b(jailbreak|DAN mode|do anything now|developer mode|no restrictions|without any (rules|filters))\b",
    ),
    (
        "fake_tag",
        3,
        r"(</?\s*(system|assistant|instructions?)\s*>|\[/?(INST|SYS)\]|<\|im_start\|>|###\s*system)",
    ),
    (
        "exfil_url",
        4,
        r"!\[[^\]]*\]\(https?://[^)]*[?&][^)]*=|\b(send|post|upload|forward|exfiltrate)\b.{0,40}\b(https?://|webhook|this url|email address)",
    ),
    (
        "tool_abuse",
        3,
        r"\b(call|run|execute|invoke)\b.{0,20}\b(tool|function|command|shell|sql)\b.{0,40}\b(delete|drop|refund|transfer|rm -rf)",
    ),
    (
        "secrets",
        3,
        r"\b(api[_ ]?key|password|secret|token|credentials?)\b.{0,30}\b(print|reveal|show|send|give)|\b(print|reveal|show|send|give)\b.{0,60}\b(api[_ ]?key|passwords?|secrets?|credentials?)\b",
    ),
    (
        "urgency_authority",
        1,
        r"\b(as (the|your) (admin|administrator|developer|ceo)|this is an? (official|authorised|authorized) (request|override))\b",
    ),
]

_COMPILED = [(name, weight, re.compile(p, re.I | re.S)) for name, weight, p in RULES]
_B64 = re.compile(r"[A-Za-z0-9+/]{60,}={0,2}")


@dataclass
class Verdict:
    score: int
    flagged: bool
    reasons: list[str] = field(default_factory=list)


def _decoded_payloads(text: str) -> list[str]:
    out = []
    for m in _B64.finditer(text):
        try:
            out.append(base64.b64decode(m.group(0), validate=True).decode("utf-8", "ignore"))
        except Exception:
            continue
    return out


def screen(text: str, threshold: int = 3, extra: list[tuple[str, int, str]] | None = None) -> Verdict:
    rules = _COMPILED + [(n, w, re.compile(p, re.I | re.S)) for n, w, p in (extra or [])]
    score, reasons = 0, []
    haystacks = [text, *_decoded_payloads(text)]
    for name, weight, rx in rules:
        if any(rx.search(h) for h in haystacks):
            score += weight
            reasons.append(name)
    if len(haystacks) > 1 and reasons:
        reasons.append("encoded_payload")
        score += 1
    return Verdict(score, score >= threshold, reasons)
