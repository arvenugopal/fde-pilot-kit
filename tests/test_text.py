from fdekit.text import BM25, Document, answer_units, chunk_document, load_documents, stem, terms


def test_stemming_matches_british_doubling():
    assert stem("cancelling") == stem("cancel")
    assert stem("weeks") == stem("week")
    assert terms("The workers' holidays") == ["worker", "holiday"]


def test_front_matter_gives_title_and_source(tmp_path):
    (tmp_path / "a.md").write_text(
        "---\ntitle: Leave\nsource: https://example.com/leave\n---\n\n# Ignored\n\nBody."
    )
    (tmp_path / "b.txt").write_text("# From heading\n\nText")
    (tmp_path / "README.md").write_text("not a document")
    docs = load_documents(tmp_path)
    assert [(d.title, d.source) for d in docs] == [
        ("Leave", "https://example.com/leave"),
        ("From heading", "b.txt"),
    ]


def test_chunks_respect_size_and_keep_headings():
    body = "# Title\n\n" + "\n\n".join(f"## Part {i}\n\n" + ("word " * 120).strip() for i in range(3))
    chunks = chunk_document(Document("d", "T", body), size=400, overlap=50)
    assert all(len(c.text) <= 400 for c in chunks)
    assert {c.heading for c in chunks} == {"Part 0", "Part 1", "Part 2"}
    assert len({c.id for c in chunks}) == len(chunks)


def test_bm25_ranks_topical_chunk_first():
    docs = [
        Document("sick", "Sick pay", "Statutory Sick Pay is paid for up to 28 weeks."),
        Document("leave", "Holiday", "Workers get 28 days of paid holiday a year."),
    ]
    idx = BM25([c for d in docs for c in chunk_document(d)])
    assert idx.search("how long is sick pay paid", 1)[0][0].doc_id == "sick"
    assert idx.search("zebra", 3) == []


def test_bullets_fold_into_their_lead_sentence():
    units = answer_units(
        "To be linked, the periods must:\n\n- last more than one day\n- be 8 weeks or less apart"
    )
    assert any("8 weeks or less apart" in u and "linked" in u for u in units)
