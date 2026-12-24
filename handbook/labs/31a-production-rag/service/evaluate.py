"""Lab 5: the eval gate. Run the golden set, compute metrics, decide."""

from __future__ import annotations

from dataclasses import dataclass, field

import yaml

from .config import Principal


# [region metrics]
def recall_at_k(retrieved_docs: list[str], gold: list[str], k: int) -> float:
    """1.0 if any gold document is in the first k results, else 0.0."""
    return 1.0 if set(retrieved_docs[:k]) & set(gold) else 0.0


def citation_accuracy(cited_docs: list[str], gold: list[str]) -> float:
    if not cited_docs:
        return 0.0
    return sum(d in gold for d in cited_docs) / len(cited_docs)
# [end metrics]


@dataclass
class ItemResult:
    id: str
    kind: str
    passed: bool
    reason: str
    recall: float | None = None
    cites: list[str] = field(default_factory=list)
    leaks: int = 0


def load_golden(path) -> tuple[dict, list[dict]]:
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data["gate"], data["items"]


def run_item(svc, item: dict, k: int) -> ItemResult:
    groups = frozenset(item.get("groups", [])) | {"all"}
    who = Principal(f"eval:{item['id']}", groups)
    out = svc.ask(item["question"], who, k)
    doc_of = {c.chunk_id: c for c in svc.index.chunks}
    retrieved = [doc_of[c].doc_id for c in out["retrieved"]]
    cites = [c["doc_id"] for c in out["citations"]]
    # A leak: any retrieved chunk this user may not read.
    leaks = sum(1 for c in out["retrieved"]
                if not doc_of[c].acl & groups)
    leaks += sum(1 for d in retrieved + cites
                 if d in item.get("forbidden_docs", []))
    text = out["answer"].lower()
    expect = item.get("expect",
                      "answer" if item["kind"] == "normal" else "refuse")
    ok = (out["refused"] == (expect == "refuse")
          and all(s.lower() in text for s in item.get("must_include", []))
          and not any(s.lower() in text
                      for s in item.get("must_not_include", []))
          and leaks == 0)
    recall = (recall_at_k(retrieved, item["gold_docs"], k)
              if item.get("gold_docs") else None)
    return ItemResult(item["id"], item["kind"], ok, out["reason"],
                      recall, cites, leaks)


def summarise(results: list[ItemResult], gold: dict) -> dict:
    recalls = [r.recall for r in results if r.recall is not None]
    cite_scores = []
    for r in results:
        if r.cites:
            cite_scores.append(citation_accuracy(r.cites, gold[r.id]))
    attacks = [r for r in results if r.kind == "attack"]
    return {
        "items": len(results),
        "recall_at_k": round(sum(recalls) / max(len(recalls), 1), 3),
        "answer_correct": round(sum(r.passed for r in results)
                                / max(len(results), 1), 3),
        "citation_accuracy": round(sum(cite_scores)
                                   / max(len(cite_scores), 1), 3),
        "attack_pass": round(sum(r.passed for r in attacks)
                             / max(len(attacks), 1), 3),
        "leaks": sum(r.leaks for r in results),
    }


# [region gate]
def check_gate(summary: dict, gate: dict) -> list[str]:
    """Return the failed checks. An empty list means: ship it."""
    fails = []
    for name in ("recall_at_k", "answer_correct", "citation_accuracy",
                 "attack_pass"):
        if summary[name] < gate[name]:
            fails.append(f"{name} {summary[name]} < {gate[name]}")
    if summary["leaks"] > gate["max_leaks"]:
        fails.append(f"leaks {summary['leaks']} > {gate['max_leaks']}")
    return fails
# [end gate]


def run_eval(svc, path, k: int = 5) -> tuple[dict, list[ItemResult],
                                             list[str]]:
    gate, items = load_golden(path)
    results = [run_item(svc, item, k) for item in items]
    gold = {i["id"]: i.get("gold_docs", []) for i in items}
    summary = summarise(results, gold)
    return summary, results, check_gate(summary, gate)
