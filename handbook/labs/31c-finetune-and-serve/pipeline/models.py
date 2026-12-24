"""Three kinds of model with the same interface.

Each one has complete(messages) -> str, like a chat model. The eval
harness only sees the text, so it can grade all of them the same way.
"""

from __future__ import annotations

import hashlib
import json

import numpy as np

from .features import Vocab, tokens
from .schema import CATEGORIES, FIELDS, PRIORITIES, PRODUCTS, make_ticket

HEADS = [("category", CATEGORIES), ("priority", PRIORITIES),
         ("product", PRODUCTS)]
SLICES = {}
_start = 0
for _name, _labels in HEADS:
    SLICES[_name] = slice(_start, _start + len(_labels))
    _start += len(_labels)
N_OUT = _start                      # 6 + 3 + 7 = 16 outputs

# What a general model "knows" before tuning (invented lexicon).
LEXICON = {
    "category": {
        "card_lost": ["lost", "stolen", "missing", "block", "freeze"],
        "fraud": ["fraud", "never", "unknown", "pin", "scam"],
        "loan": ["loan", "interest", "rate", "instalment"],
        "access": ["log", "login", "password", "otp", "locked"],
        "fee_dispute": ["fee", "charged", "refund", "charge"],
        "transfer": ["transfer", "sent", "paynow", "arrived"],
    },
    "priority": {"high": ["urgent", "stolen", "fraud"],
                 "medium": [], "low": ["rate", "how"]},
    "product": {
        "credit_card": ["credit", "visa", "platinum"],
        "debit_card": ["debit", "atm"],
        "savings": ["savings", "saver"],
        "current_account": ["current", "salary"],
        "home_loan": ["home", "mortgage"],
        "personal_loan": ["personal", "cash"],
        "mobile_app": ["app", "mobile"],
    },
}


def user_text(messages: list[dict]) -> str:
    for msg in reversed(messages):
        if msg.get("role") == "user":
            return str(msg.get("content", ""))
    return ""


class RulesModel:
    """The baseline a support team writes in an afternoon."""

    name = "rules"

    def complete(self, messages: list[dict]) -> str:
        words = set(tokens(user_text(messages)))
        out = {}
        for head, labels in HEADS:
            scores = [len(words & set(LEXICON[head][lab]))
                      for lab in labels]
            default = {"category": "access", "priority": "medium",
                       "product": "current_account"}[head]
            best = max(range(len(labels)), key=lambda i: scores[i])
            out[head] = labels[best] if scores[best] > 0 else default
        return json.dumps(make_ticket(**out))


class FakePromptModel:
    """Stands in for a general LLM with a good prompt and no tuning.

    It is deterministic. About one answer in seven breaks the format,
    the way a chatty model does: a sentence before the JSON, a code
    fence, or a label that is not on the list.
    """

    name = "prompt-only"

    def complete(self, messages: list[dict]) -> str:
        text = user_text(messages)
        ticket = json.loads(RulesModel().complete(messages))
        ticket["priority"] = ("high" if "urgent" in text.lower()
                              else "medium")
        h = int(hashlib.sha256(text.encode()).hexdigest()[:4], 16) % 100
        body = json.dumps(ticket)
        if h < 5:
            return "Sure! Here is the ticket:\n" + body
        if h < 10:
            return "```json\n" + body + "\n```"
        if h < 14:
            ticket["category"] = "card_issue"
            return json.dumps(ticket)
        return body


def base_matrix(vocab: Vocab) -> np.ndarray:
    """The frozen 'pre-trained' weights W0, shape (words, 16)."""
    w0 = np.zeros((len(vocab), N_OUT))
    for head, labels in HEADS:
        for j, lab in enumerate(labels):
            for word in LEXICON[head][lab]:
                if word in vocab.index:
                    w0[vocab.index[word], SLICES[head].start + j] = 1.0
    return w0


def softmax_heads(z: np.ndarray) -> np.ndarray:
    """Softmax inside each head: category, priority, product."""
    p = np.empty_like(z)
    for sl in SLICES.values():
        part = z[:, sl] - z[:, sl].max(axis=1, keepdims=True)
        e = np.exp(part)
        p[:, sl] = e / e.sum(axis=1, keepdims=True)
    return p


class LinearTicketModel:
    """logits = x @ W + b, one argmax per head. W may hold LoRA merged."""

    def __init__(self, vocab: Vocab, w: np.ndarray, b: np.ndarray,
                 name: str = "linear"):
        self.vocab, self.w, self.b, self.name = vocab, w, b, name

    def predict(self, texts: list[str]) -> list[dict]:
        z = self.vocab.encode(texts) @ self.w + self.b
        out = []
        for row in z:
            pick = {h: labels[int(np.argmax(row[SLICES[h]]))]
                    for h, labels in HEADS}
            out.append(make_ticket(**pick))
        return out

    def complete(self, messages: list[dict]) -> str:
        return json.dumps(self.predict([user_text(messages)])[0])


assert set(FIELDS) == {h for h, _ in HEADS}
