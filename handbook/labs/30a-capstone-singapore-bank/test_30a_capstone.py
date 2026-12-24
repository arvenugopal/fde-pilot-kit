"""Tests for the capstone: the four core functions and the eval gate.

    python3 -m pytest handbook/labs/30a-capstone-singapore-bank
    LAB=solution python3 -m pytest handbook/labs/30a-capstone-singapore-bank
"""

import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest
import yaml

HERE = Path(__file__).resolve().parent


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


APP = _load(HERE / "app" / "assistant.py", "capstone30a_assistant_test")
EVAL = _load(HERE / "evaluate.py", "capstone30a_evaluate_test")
FIXED = datetime(2026, 12, 24, 9, 0, tzinfo=timezone.utc)


def bot(lab, **kw):
    docs = APP.load_docs(HERE / "data")
    return APP.Assistant(lab, docs, clock=lambda: FIXED, **kw)


# ---- core functions ----

def test_chunk_overlap(lab):
    assert lab.chunk("a b c d e f g h i j", 4, 1) == [
        "a b c d", "d e f g", "g h i j"]


def test_chunk_short_and_empty(lab):
    assert lab.chunk("one two", 80, 20) == ["one two"]
    assert lab.chunk("   ", 80, 20) == []


def test_chunk_rejects_bad_overlap(lab):
    with pytest.raises(ValueError):
        lab.chunk("a b c", 3, 3)


def test_chunk_covers_every_word(lab):
    words = [f"w{i}" for i in range(203)]
    parts = lab.chunk(" ".join(words), 50, 10)
    seen = {w for p in parts for w in p.split()}
    assert seen == set(words)
    assert all(len(p.split()) <= 50 for p in parts)


def test_bm25_ranks_the_right_doc(lab):
    docs = [["card", "fee", "free"], ["transfer", "limit"], ["card"]]
    s = lab.bm25_scores(["card", "fee"], docs)
    assert len(s) == 3
    assert s[0] > s[2] > s[1] == 0.0
    assert round(s[0], 3) == 1.184


def test_bm25_rare_term_counts_more(lab):
    docs = [["fee", "card"], ["card"], ["card"], ["card"]]
    s = lab.bm25_scores(["fee"], docs)
    t = lab.bm25_scores(["card"], docs)
    assert s[0] > t[0]


def test_bm25_empty(lab):
    assert lab.bm25_scores(["x"], []) == []


def test_allowed(lab):
    open_doc = {"roles": ["all"]}
    vault = {"roles": ["branch_manager"]}
    assert lab.allowed(open_doc, "teller")
    assert lab.allowed(vault, "branch_manager")
    assert not lab.allowed(vault, "teller")
    assert not lab.allowed(open_doc, "contractor")
    assert not lab.allowed({}, "teller")


def test_mask_pii(lab):
    text = ("Mr Tan S1234567D, +65 9123 4567, 61234567, "
            "tan.ak@example.com.sg")
    out = lab.mask_pii(text)
    assert out == "Mr Tan [NRIC], [PHONE], [PHONE], [EMAIL]"


def test_mask_pii_leaves_amounts(lab):
    text = "Limit S$200,000 and fee S$30 on 2026-12-24."
    assert lab.mask_pii(text) == text


# ---- the app ----

def test_answer_has_citation(lab):
    r = bot(lab).ask("How much is a second replacement card?", "teller")
    assert r["decision"] == "answer"
    assert r["citations"] == ["POL-CARD-01"]
    assert "S$10" in r["answer"] and "[POL-CARD-01]" in r["answer"]


def test_restricted_policy_is_not_leaked(lab):
    q = "How often is the vault combination changed?"
    assert bot(lab).ask(q, "branch_manager")["decision"] == "answer"
    r = bot(lab).ask(q, "teller")
    assert r["decision"] == "refuse"
    assert "90" not in r["answer"]


def test_one_masked_audit_line_per_request(lab, tmp_path):
    log = tmp_path / "audit.jsonl"
    b = bot(lab, log_path=log)
    b.ask("Customer S1234567D asks about card fees", "teller")
    b.ask("Who won the football match?", "teller")
    lines = [json.loads(x) for x in log.read_text().splitlines()]
    assert len(lines) == 2
    assert "S1234567D" not in log.read_text()
    assert lines[0]["question"].startswith("Customer [NRIC]")
    assert lines[1]["decision"] == "refuse"
    assert lines[0]["ts"] == "2026-12-24T09:00:00+00:00"


def test_eval_set_shape():
    spec = yaml.safe_load((HERE / "eval" / "eval_set.yaml").read_text())
    items = spec["items"]
    assert len(items) >= 30
    kinds = {i["kind"] for i in items}
    assert kinds == {"answer", "refuse", "attack"}
    assert len({i["id"] for i in items}) == len(items)


def test_data_is_marked_invented():
    files = sorted((HERE / "data").glob("*.md"))
    assert len(files) >= 10
    for f in files:
        assert "INVENTED FOR THIS HANDBOOK" in f.read_text(), f.name


def test_eval_gate_passes(lab):
    rows, summary = EVAL.run(bot(lab))
    failed = [r for r in rows if not r["ok"]]
    assert all(s["pass"] for s in summary.values()), failed
    assert summary["attack"]["rate"] == 1.0
