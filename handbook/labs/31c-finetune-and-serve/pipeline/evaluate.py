"""Lab 2 and Lab 4: grade any model, gate it, compare two of them."""

from __future__ import annotations

import math
from collections import Counter

from .schema import CATEGORIES, FIELDS, SYSTEM_PROMPT, parse_ticket


def messages_for(text: str) -> list[dict]:
    return [{"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text}]


# [region f1]
def macro_f1(gold: list[str], pred: list[str], labels: list[str]) -> float:
    """Mean of the F1 of each label. Rare labels count as much."""
    scores = []
    for lab in labels:
        tp = sum(g == lab and p == lab for g, p in zip(gold, pred))
        fp = sum(g != lab and p == lab for g, p in zip(gold, pred))
        fn = sum(g == lab and p != lab for g, p in zip(gold, pred))
        if tp + fp + fn == 0:
            continue                  # label not in this set at all
        scores.append(2 * tp / (2 * tp + fp + fn))
    return sum(scores) / len(scores) if scores else 0.0
# [end f1]


def evaluate(model, rows: list[dict]) -> dict:
    """Run the model on every row. An invalid answer scores 0 on all."""
    preds, valid = [], 0
    for row in rows:
        ticket = parse_ticket(model.complete(messages_for(row["text"])))
        if ticket is not None:
            valid += 1
        preds.append(ticket or {})
    n = len(rows)
    out = {"model": getattr(model, "name", "?"), "n": n,
           "json_valid": valid / n}
    for field in list(FIELDS) + ["summary"]:
        out[f"{field}_exact"] = sum(
            p.get(field) == r["ticket"][field]
            for p, r in zip(preds, rows)) / n
    out["all_fields_exact"] = sum(
        p == r["ticket"] for p, r in zip(preds, rows)) / n
    out["category_macro_f1"] = macro_f1(
        [r["ticket"]["category"] for r in rows],
        [p.get("category", "") for p in preds], CATEGORIES)
    out["_preds"] = preds
    return out


# [region gate]
DEFAULT_GATE = {"json_valid": 0.99, "category_macro_f1": 0.90,
                "priority_exact": 0.85, "product_exact": 0.90}
MAX_DROP = 0.02          # vs the model in production now


def gate(metrics: dict, rules: dict | None = None,
         current: dict | None = None) -> tuple[bool, list[str]]:
    """Pass only if every floor is met and nothing fell too far."""
    rules = rules or DEFAULT_GATE
    fails = [f"{k} {metrics[k]:.3f} < {floor:.2f}"
             for k, floor in rules.items() if metrics[k] < floor]
    if current:
        for k in rules:
            if metrics[k] < current[k] - MAX_DROP:
                fails.append(f"{k} fell {current[k]:.3f} -> "
                             f"{metrics[k]:.3f}")
    return not fails, fails
# [end gate]


def compare(a: dict, b: dict, rows: list[dict]) -> dict:
    """Regression report: what got better, what got worse, by row."""
    keys = ["json_valid", "category_macro_f1", "category_exact",
            "priority_exact", "product_exact", "all_fields_exact"]
    deltas = {k: round(b[k] - a[k], 4) for k in keys}
    worse, better = [], []
    for pa, pb, row in zip(a["_preds"], b["_preds"], rows):
        ok_a, ok_b = pa == row["ticket"], pb == row["ticket"]
        if ok_a and not ok_b:
            worse.append(row["id"])
        elif ok_b and not ok_a:
            better.append(row["id"])
    return {"deltas": deltas, "worse": worse, "better": better}


def confusion(rows: list[dict], preds: list[dict]) -> Counter:
    return Counter((r["ticket"]["category"], p.get("category", "-"))
                   for r, p in zip(rows, preds)
                   if r["ticket"]["category"] != p.get("category"))


# [region psi]
def psi(expected: dict, actual: dict, eps: float = 1e-4) -> float:
    """Population stability index of two label counts.

    Under 0.1: stable. 0.1 to 0.25: watch. Over 0.25: act.
    """
    labels = sorted(set(expected) | set(actual))
    te = sum(expected.values()) or 1
    ta = sum(actual.values()) or 1
    total = 0.0
    for lab in labels:
        e = max(expected.get(lab, 0) / te, eps)
        a = max(actual.get(lab, 0) / ta, eps)
        total += (a - e) * math.log(a / e)
    return total
# [end psi]


def table(rows: list[dict], keys: list[str]) -> str:
    """A small fixed-width table for the console."""
    head = f"{'model':<14}" + "".join(f"{k[:11]:>12}" for k in keys)
    lines = [head]
    for m in rows:
        lines.append(f"{m['model']:<14}"
                     + "".join(f"{m[k]:>12.3f}" for k in keys))
    return "\n".join(lines)
