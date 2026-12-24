"""Track 3 exercises. Fill in each TODO, then run the tests.

    python3 -m pytest handbook/labs/31c-finetune-and-serve/exercises
"""

from __future__ import annotations

import hashlib  # noqa: F401  (your answer needs it)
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
    # TODO: three re.sub calls, e-mail first, then card, then phone
    raise NotImplementedError(
        "scrub_pii: three re.sub calls, e-mail first, then card, then phone")


def split_of(text: str, val_pct: int = 15, test_pct: int = 20) -> str:
    """'train', 'val' or 'test' from a hash of normalise(text)."""
    # TODO: sha256 of normalise(text), int(hex[:8], 16) % 100
    raise NotImplementedError(
        "split_of: sha256 of normalise(text), int(hex[:8], 16) % 100")


# Lab 2 ------------------------------------------------------------------
def macro_f1(gold: list[str], pred: list[str], labels: list[str]) -> float:
    """Mean F1 over the labels that appear in gold or pred."""
    # TODO: count tp, fp, fn per label; F1 = 2tp / (2tp + fp + fn)
    raise NotImplementedError(
        "macro_f1: count tp, fp, fn per label; F1 = 2tp / (2tp + fp + fn)")


# Lab 3 ------------------------------------------------------------------
def lora_forward(x, w0, a, b, alpha: float, rank: int):
    """logits = x @ W0 + (alpha / rank) * (x @ A) @ B."""
    # TODO: base path plus scaled low-rank path
    raise NotImplementedError(
        "lora_forward: base path plus scaled low-rank path")


# Lab 5 ------------------------------------------------------------------
def quantize_int8(w: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per column: scale = max(|w|) / 127, q = round(w / scale)."""
    # TODO: max(|w|) per column / 127, guard 0, np.clip
    raise NotImplementedError(
        "quantize_int8: max(|w|) per column / 127, guard 0, np.clip")


# Lab 6 ------------------------------------------------------------------
def canary_route(user: str, percent: int, salt: str = "tt") -> str:
    """'canary' if sha256(salt:user) % 100 < percent, else 'production'."""
    # TODO: same idea as split_of, with the salt in the text
    raise NotImplementedError(
        "canary_route: same idea as split_of, with the salt in the text")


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
