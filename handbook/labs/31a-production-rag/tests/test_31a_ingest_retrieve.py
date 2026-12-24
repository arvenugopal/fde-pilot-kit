"""Lab 1 and 2: ingest, re-index by hash, hybrid search, access filter."""

import shutil

import pytest
from rag_service.config import DEFAULT_CORPUS
from rag_service.ingest import (DocumentStore, IngestError, parse_document,
                                split_sections, window)
from rag_service.retrieve import BM25, HashEmbedder, HybridIndex, rrf, tokens


def test_front_matter_and_missing_acl():
    doc = parse_document("---\nid: a\ntitle: A\nacl: [hr]\n---\n# A\nx\n", "a")
    assert doc.acl == frozenset({"hr"}) and doc.doc_id == "a"
    with pytest.raises(IngestError):
        parse_document("---\nid: b\ntitle: B\n---\n# B\ny\n", "b")


def test_sections_never_cross_headings():
    body = "# T\n\n## One\nalpha beta\n\n## Two\ngamma\n"
    assert split_sections(body) == [("One", "alpha beta"), ("Two", "gamma")]


def test_window_overlap():
    words = [str(i) for i in range(10)]
    parts = window(words, size=4, overlap=1)
    assert parts[0] == ["0", "1", "2", "3"] and parts[1][0] == "3"
    assert parts[-1][-1] == "9"
    with pytest.raises(ValueError):
        window(words, 4, 4)


def test_sync_is_incremental(tmp_path):
    corpus = tmp_path / "c"
    shutil.copytree(DEFAULT_CORPUS, corpus)
    store = DocumentStore()
    first = store.sync(corpus)
    assert len(first.added) == 10 and not first.failed
    v1 = store.version()
    again = store.sync(corpus)
    assert not again.added and len(again.unchanged) == 10
    assert store.version() == v1
    path = corpus / "leave-policy.md"
    path.write_text(path.read_text() + "\nNew line.\n")
    (corpus / "vendor-faq.md").unlink()
    (corpus / "broken.md").write_text("no front matter")
    third = store.sync(corpus)
    assert third.changed == ["leave-policy"]
    assert third.removed == ["vendor-faq"]
    assert third.failed and "broken.md" in third.failed[0]
    assert store.version() != v1
    assert all(c.doc_id != "vendor-faq" for c in store.all_chunks())


def test_tokens_and_bm25():
    assert tokens("How many Days of leave?") == ["day", "leave"]
    bm = BM25([["leave", "day"], ["hotel"], ["leave"]])
    assert bm.score(["hotel"], 1) > 0 and bm.score(["hotel"], 0) == 0


def test_embedder_is_deterministic_and_normalised():
    a = HashEmbedder().embed("annual leave days")
    b = HashEmbedder().embed("annual leave days")
    assert (a == b).all() and abs(float(a @ a) - 1.0) < 1e-5


def test_rrf_prefers_agreement():
    fused = rrf([["a", "b", "c"], ["c", "b", "a"], ["b"]])
    assert fused[0][0] == "b"


def test_access_filter_before_ranking():
    store = DocumentStore()
    store.sync(DEFAULT_CORPUS)
    index = HybridIndex(store.all_chunks())
    staff = frozenset({"all", "staff"})
    hits = index.search("code name for the acquisition", staff, k=20)
    assert hits and all("board" not in h.chunk.doc_id for h in hits)
    execs = frozenset({"all", "execs"})
    top = index.search("code name for the acquisition", execs, k=1)
    assert top[0].chunk.doc_id == "board-notes-2026q4"
    assert index.search("anything", frozenset({"nobody"})) == []
