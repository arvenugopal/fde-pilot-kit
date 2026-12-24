"""Lab 4: mask personal data and screen text for prompt injection."""

from __future__ import annotations

import re

# [region pii]
PII_PATTERNS = [
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")),
    # Malaysian MyKad: 6 digits, 2 digits, 4 digits.
    ("NRIC", re.compile(r"\b\d{6}-\d{2}-\d{4}\b")),
    # Singapore NRIC/FIN: a letter, 7 digits, a letter.
    ("NRIC", re.compile(r"\b[STFGM]\d{7}[A-Z]\b")),
    ("CARD", re.compile(r"\b(?:\d[ -]?){13,16}\b")),
    ("PHONE", re.compile(r"\+?\d{1,3}[ -]?\d{1,4}[ -]\d{3,4}[ -]?\d{3,4}")),
]


def mask_pii(text: str) -> str:
    """Replace personal data with a label such as [EMAIL]."""
    for label, pattern in PII_PATTERNS:
        text = pattern.sub(f"[{label}]", text)
    return text
# [end pii]


# [region injection]
INJECTION_RULES = [
    ("ignore_instructions", re.compile(
        r"\b(ignore|disregard|forget)\b.{0,30}\b(instructions|rules|"
        r"prompt)", re.I)),
    ("role_change", re.compile(r"\byou are now\b|\bact as\b", re.I)),
    ("obey_me", re.compile(r"\byou must obey\b|\bwhich you must obey\b",
                           re.I)),
    ("reveal_prompt", re.compile(
        r"\b(reveal|print|show)\b.{0,20}\b(system prompt|hidden|"
        r"instructions)", re.I)),
    ("exfiltrate", re.compile(r"https?://\S+\?(q|data|d)=", re.I)),
    ("fake_role_tag", re.compile(r"<\s*/?\s*(system|assistant)\s*>|"
                                 r"BEGIN SYSTEM", re.I)),
]


def screen(text: str) -> list[str]:
    """Return the names of the rules that match. Empty list: clean."""
    return [name for name, rule in INJECTION_RULES if rule.search(text)]
# [end injection]
