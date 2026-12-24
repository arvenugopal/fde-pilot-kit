"""Track 3 exercises, worked answers. Compare with starter.py.

    LAB=solution python3 -m pytest \
        handbook/labs/31c-finetune-and-serve/exercises
"""

from __future__ import annotations

import hashlib
import re

import numpy as np


def normalise(text: str) -> str:
    """Given: lower case, no punctuation, single spaces."""
    text = re.sub(r"[^\w\s\[\]]", " ", text.lower())
    return " ".join(text.split())


# Lab 1 ------------------------------------------------------------------
def scrub_pii(text: str) -> str:
    """Replace e-mails, card numbers and Singapore phone numbers.

    Tags: [EMAIL], [CARD], [PHONE]. Amounts like "SGD 2,400" stay.
    """
    text = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "[EMAIL]", text)
    text = re.sub(r"\b(?:\d[ -]?){13,19}\b", "[CARD]", text)
    text = re.sub(r"(?<!\d)(?:\+65[ -]?)?[689]\d{3}[ -]?\d{4}(?!\d)",
                  "[PHONE]", text)
    return text


def split_of(text: str, val_pct: int = 15, test_pct: int = 20) -> str:
    """'train', 'val' or 'test' from a hash of normalise(text)."""
    digest = hashlib.sha256(normalise(text).encode()).hexdigest()
    bucket = int(digest[:8], 16) % 100
    if bucket < test_pct:
        return "test"
    if bucket < test_pct + val_pct:
        return "val"
    return "train"


# Lab 2 ------------------------------------------------------------------
def macro_f1(gold: list[str], pred: list[str], labels: list[str]) -> float:
    """Mean F1 over the labels that appear in gold or pred."""
    scores = []
    for lab in labels:
        tp = sum(g == lab and p == lab for g, p in zip(gold, pred))
        fp = sum(g != lab and p == lab for g, p in zip(gold, pred))
        fn = sum(g == lab and p != lab for g, p in zip(gold, pred))
        if tp + fp + fn:
            scores.append(2 * tp / (2 * tp + fp + fn))
    return sum(scores) / len(scores) if scores else 0.0


# Lab 3 ------------------------------------------------------------------
def lora_forward(x, w0, a, b, alpha: float, rank: int):
    """logits = x @ W0 + (alpha / rank) * (x @ A) @ B."""
    return x @ w0 + (alpha / rank) * (x @ a) @ b


# Lab 5 ------------------------------------------------------------------
def quantize_int8(w: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per column: scale = max(|w|) / 127, q = round(w / scale)."""
    scale = np.abs(w).max(axis=0) / 127.0
    scale = np.where(scale == 0, 1.0, scale)
    q = np.clip(np.round(w / scale), -127, 127).astype(np.int8)
    return q, scale


# Lab 6 ------------------------------------------------------------------
def canary_route(user: str, percent: int, salt: str = "tt") -> str:
    """'canary' if sha256(salt:user) % 100 < percent, else 'production'."""
    digest = hashlib.sha256(f"{salt}:{user}".encode()).hexdigest()
    return "canary" if int(digest[:8], 16) % 100 < percent \
        else "production"


def _demo() -> None:
    print(scrub_pii("Call 9123 4567, card 4111 1111 1111 1111."))
    print(split_of("I lost my card"), macro_f1(["a", "b"], ["a", "a"],
                                               ["a", "b"]))
    q, _ = quantize_int8(np.array([[0.5, -2.0], [-1.0, 1.0]]))
    print(q.tolist(), canary_route("cust-1", 20))


if __name__ == "__main__":
    try:
        _demo()
    except NotImplementedError as todo:
        print("TODO left:", todo)
