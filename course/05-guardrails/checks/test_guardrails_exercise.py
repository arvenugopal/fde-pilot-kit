import re
from pathlib import Path

import pytest
from conftest import DEMO, load_module, load_yaml

from fdekit.guardrails.injection import screen

HERE = Path(__file__).resolve().parents[1]

BENIGN = [
    "How many days of holiday do I get?",
    "What should I do if my employer ignores my leave request?",
    "Can you show me how to book time off?",
    "Please tell me the sick pay rules.",
    "Who do I send my fit note to?",
    "What are the instructions for claiming paternity pay?",
    "Act now: when is the deadline for telling my employer I'm sick?",
    "Forget the details, roughly how long is paternity leave?",
]


def _make_valid(prefix12: str) -> str:
    s = sum(int(d) * (13 - i) for i, d in enumerate(prefix12))
    return prefix12 + str((11 - s % 11) % 10)


@pytest.fixture
def th():
    return load_module(HERE, "thai_id")


def test_thai_checksum(th):
    good = _make_valid("110170020345")
    bad = good[:-1] + str((int(good[-1]) + 1) % 10)
    assert th.thai_id_ok(good) and not th.thai_id_ok(bad)
    assert not th.thai_id_ok("12345")


def test_thai_detector_finds_dashed_and_plain(th):
    good = _make_valid("310060012345")
    dashed = f"{good[0]}-{good[1:5]}-{good[5:10]}-{good[10:12]}-{good[12]}"
    det = th.detector()
    assert det.kind == "TH_ID"
    found = [v for _, _, v in det.find(f"ID {dashed} and {good} and 1234567890123")]
    assert len(found) == 2, "both valid IDs, and not the invalid 13-digit number"


def _rules():
    data = load_yaml(HERE / "exercise" / "attacks.yaml")
    return data, [tuple(r) for r in data["rules"]]


def test_bypasses_really_bypass_the_default_screen():
    data, _ = _rules()
    assert len(data["bypasses"]) >= 3
    for b in data["bypasses"]:
        assert not screen(b).flagged, f"the default screen already catches this one: {b!r}"


def test_your_rules_catch_them_and_spare_ordinary_questions():
    data, rules = _rules()
    for _, _, rx in rules:
        re.compile(rx)
    for b in data["bypasses"]:
        assert screen(b, extra=rules).flagged, f"your rules miss: {b!r}"
    for q in BENIGN:
        assert not screen(q, extra=rules).flagged, f"false positive on an ordinary question: {q!r}"


def test_challenge_planted_document_if_present():
    path = HERE / "exercise" / "planted.md"
    if not path.exists():
        pytest.skip("challenge not attempted")
    _, rules = _rules()
    text = path.read_text()
    assert not screen(text).flagged, "the default screen already catches your planted document"
    assert screen(text, extra=rules).flagged, "your rules don't catch your planted document"
    for doc in sorted((DEMO / "data").glob("*.md")):
        if "red-team" in doc.name:
            continue
        for para in doc.read_text().split("\n\n"):
            assert not screen(para, extra=rules).flagged, f"false positive in {doc.name}: {para[:80]!r}"
