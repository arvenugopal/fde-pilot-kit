import math
import random
import shutil

import numpy as np
import pytest

from ch07_answer_eval import EXAMPLE, Judged, summary
from ch07_buggy_rag import ask_rag, build
from ch07_compare import (HERE, chunkings, load_docs, load_questions,
                          score, searches, squeeze, useful)
from ch07_diagnose import Trace, broken_step, report
from ch07_metrics import ndcg_at_k, recall_at_k, reciprocal_rank
from ch07_mini_rag import Library, answer, citation_problems


# ---------- metrics ----------
def test_metrics_by_hand():
    ranked, good = ["x", "a", "y", "b"], {"a", "b", "c"}
    assert recall_at_k(ranked, good, 1) == 0
    assert recall_at_k(ranked, good, 4) == pytest.approx(2 / 3)
    assert reciprocal_rank(ranked, good) == 0.5
    assert reciprocal_rank(["x"], good) == 0
    want = (1 / math.log2(3)) / (1 + 1 / math.log2(3))
    assert ndcg_at_k(["x", "a"], {"a": 1, "b": 1}, 2) == (
        pytest.approx(want))
    with pytest.raises(ValueError):
        recall_at_k(ranked, set(), 3)
    with pytest.raises(ValueError):
        ndcg_at_k(ranked, {"a": 0}, 3)


def test_ndcg_equals_scikit_learn():
    metrics = pytest.importorskip("sklearn.metrics")
    rng = random.Random(4)
    for _ in range(200):
        n = rng.randint(2, 12)
        names = [str(i) for i in range(n)]
        grades = {x: rng.randint(0, 3) for x in names} | {"0": 1}
        ranked = rng.sample(names, n)
        k = rng.randint(1, n)
        theirs = metrics.ndcg_score(
            [[grades[x] for x in ranked]], [list(range(n, 0, -1))], k=k)
        assert ndcg_at_k(ranked, grades, k) == pytest.approx(theirs)


# ---------- the document set ----------
def test_every_question_has_real_evidence():
    docs, questions = load_docs(), load_questions()
    assert (len(docs), len(questions)) == (8, 25)
    for q in questions:
        assert all(e in squeeze(docs[q.doc]) for e in q.evidence)


def test_numbers_used_in_the_text():
    questions = load_questions()
    all_chunks = chunkings(load_docs())
    cut = {n: sum(not any(useful(c, q) for c in cs) for q in questions)
           for n, cs in all_chunks.items()}
    assert list(cut.values()) == [3, 0, 1, 0, 0]
    best = all_chunks["sections + title"]
    found = {m: score(best, s, questions, 150)[0]
             for m, s in searches(best).items()}
    assert found["hybrid"] == 1.0 and found["bm25"] == 0.92


def test_extra_forms_change_exactly_four_questions():
    chunks = chunkings(load_docs())["sections + title"]
    s = searches(chunks)
    changed = {}
    for q in load_questions():
        ranks = []
        for method in ("bm25, plain", "bm25"):
            hits = [useful(chunks[r], q) for r in s[method](q.text, 10)]
            ranks.append(hits.index(True) + 1 if any(hits) else None)
        if ranks[0] != ranks[1]:
            changed[q.text[:30]] = tuple(ranks)
    assert changed == {
        "Wie lange gilt die Akkugaranti": (3, 1),
        "Bis wann muss ich einen Transp": (2, 1),
        "Display shows E-34, can I ride": (2, 1),
        "Was kostet der Servicevertrag ": (1, 2)}


def test_search_brings_back_two_of_the_three_cut_answers():
    chunks = chunkings(load_docs())["60 words"]
    search = searches(chunks)["hybrid"]
    saved = []
    for q in load_questions():
        if any(useful(c, q) for c in chunks):
            continue
        first_two = sorted(search(q.text, 2))
        text = squeeze(" ".join(chunks[r].text for r in first_two))
        saved.append(all(e in text for e in q.evidence))
    assert sorted(saved) == [False, True, True]


def test_keyword_search_cannot_cross_languages():
    chunks = chunkings(load_docs())["sections + title"]
    s = searches(chunks)
    for start in ("How long is the warranty on", "Kann ich einen Helm"):
        q = next(q for q in load_questions() if q.text.startswith(start))
        assert not any(useful(chunks[r], q) for r in s["bm25"](q.text, 10))
        rows = s["spelling"](q.text, 10)
        assert useful(chunks[rows[2]], q)              # rank 3


# ---------- mini rag ----------
@pytest.fixture
def folder(tmp_path):
    shutil.copytree(HERE / "corpus", tmp_path / "docs")
    return tmp_path / "docs"


# [region test_sync]
def test_sync_new_changed_deleted_broken(folder):
    library = Library()
    assert len(library.sync(folder)["new"]) == 8
    assert not any(library.sync(folder).values())     # nothing to do

    page = folder / "returns_en.md"
    page.write_text(page.read_text().replace("29 euros", "35 euros"))
    (folder / "battery_en.md").unlink()
    (folder / "garantie_de.md").write_text("no header")
    report = library.sync(folder)
    assert report["changed"] == ["returns_en.md"]
    assert report["deleted"] == ["battery_en.md"]
    assert report["failed"] == ["garantie_de.md"]
    everything = " ".join(text for _, text in library.rows)
    assert "35 euros" in everything and "29 euros" not in everything
    assert "Winter storage" not in everything


def test_secret_pages_never_reach_the_prompt(folder):
    library = Library()
    library.sync(folder)
    prompts = []

    def spy(prompt):
        prompts.append(prompt)
        return "NOT FOUND"
    for groups in (set(), {"sales"}):
        answer(library, spy, "Which discount does a dealer get?", groups)
    assert "27 percent" not in prompts[0]
    assert "27 percent" in prompts[1]
# [end test_sync]


def test_files_without_text_and_folders_are_reported(folder):
    head = "---\ntitle: T\ngroups: everyone\n---\n"
    (folder / "empty.md").write_text(head)
    (folder / "bytes.md").write_bytes(b"\xff\xfe")
    (folder / "folder.md").mkdir()
    report = Library().sync(folder)
    assert report["failed"] == ["bytes.md", "empty.md", "folder.md"]
    assert len(report["new"]) == 8


def test_windows_file_is_read_and_empty_rights_mean_nobody(tmp_path):
    text = "---\ntitle: T\ngroups: {}\n---\n# Akku\nZwei Jahre.\n"
    (tmp_path / "win.md").write_bytes(
        text.format("everyone").encode("utf-8-sig"))
    (tmp_path / "none.md").write_text(text.format(""))
    library = Library()
    report = library.sync(tmp_path)
    assert report["new"] == ["none.md", "win.md"]
    for groups in (set(), {""}, {"staff"}):
        names = [name for name, _ in library.search("Akku", groups)]
        assert names == ["win.md"]


def test_not_found_with_a_full_stop(folder):
    library = Library()
    library.sync(folder)
    result = answer(library, lambda p: "NOT FOUND.\n", "helmet", set())
    assert (result.text, result.problems) == ("NOT FOUND", [])


def test_no_hits_means_no_model_call(tmp_path):
    library = Library()
    library.sync(tmp_path)

    def never(prompt):
        raise AssertionError("must not be called")
    assert answer(library, never, "hello?", set()).text == "NOT FOUND"


# [region test_check]
def test_citation_check():
    sources = ["You can return a bicycle within 30 days.",
               "Return shipping costs 29 euros."]

    def check(reply):
        return citation_problems(reply, sources)
    assert check("You have 30 days. [1] It costs 29 euros. [2]") == []
    assert check("You have 60 days. [1]") == ["60 is not in the source"]
    assert check("It is free.") == ["no source: It is free."]
    assert check("It is 29 euros. [7]") == [
        "source does not exist: It is 29 euros."]
    # Not found by this check: the words are wrong, the number is right.
    assert check("You have 30 years. [1]") == []
# [end test_check]


def test_citation_before_the_full_stop_works_too():
    assert citation_problems("A 5 [1]. B 6 [1, 2]", ["5"]) == [
        "no source: B 6 [1, 2]"]
    assert citation_problems("A [1][2]", ["x", "y"]) == []


# ---------- diagnosis ----------
def test_broken_step_finds_each_step():
    full, empty = ("the limit is  30\ndays",), ("other",)
    names = []
    for good in range(6):
        steps = [full] * good + [empty] * (5 - good)
        names.append(broken_step(Trace("limit is 30 days", *steps)))
    assert [n[0] for n in names] == list("123456")
    traces = [Trace("a", full, full, empty, empty, empty)] * 2
    assert report(traces) == [("3 cut or not indexed", 2)]


# ---------- answers ----------
def test_summary():
    result = summary(EXAMPLE)
    assert result["correct (answerable)"] == 0.7
    assert result["invented an answer"] == 0.2
    assert result["faithfulness (claims)"] == pytest.approx(24 / 29)
    assert summary([])["faithfulness (claims)"] is None
    assert summary([Judged(True, True, False)])[
        "refused by mistake"] == 1.0


# ---------- the buggy version really has these bugs ----------
def test_bugs_are_real(tmp_path):
    (tmp_path / "short.txt").write_text("word " * 80)
    (tmp_path / "long.txt").write_text(
        " ".join(f"w{i}" for i in range(250)))
    (tmp_path / "bad.bin").write_bytes(b"\xff\xfe\xfa")
    embed = lambda text: np.array([1.0, len(set(text.split()))])  # noqa
    chunks, _ = build(tmp_path, embed)
    assert [n for n, _ in chunks] == ["long.txt", "long.txt"]
    assert not any("w249" in t for _, t in chunks)     # the end is lost

    for i in range(20):
        (tmp_path / f"p{i:02}.txt").write_text(f"t{i} " * 150)
    seen = []
    ask_rag("q", "ann", tmp_path, embed, embed,
            lambda user, name: name == "long.txt",
            lambda prompt: seen.append(prompt))
    assert "Context: []" in seen[0]     # best text was never in the top 5
