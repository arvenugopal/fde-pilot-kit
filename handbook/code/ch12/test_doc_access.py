from doc_access import Document, can_read, readable_labels, search


def doc(name: str, *labels: str) -> Document:
    return Document(name, frozenset(labels))


def test_groups_add_up():
    labels = readable_labels(["all-staff", "finance-emea"])
    assert labels == {"public", "finance"}


def test_unknown_empty_duplicate_and_unicode_groups():
    assert readable_labels([]) == frozenset()
    assert readable_labels(["Büro", "FINANCE-EMEA"]) == frozenset()
    assert readable_labels(["legal", "legal"]) == {"contracts", "finance"}


def test_document_without_label_is_closed():
    everything = readable_labels(["all-staff", "finance-emea", "legal"])
    assert not can_read(everything, doc("lost"))


def test_filter_before_top_k():
    ranked = [doc("a", "contracts"), doc("b", "contracts"),
              doc("c", "public"), doc("d", "public")]
    labels = readable_labels(["all-staff"])
    found = [hit.doc_id for hit in search(ranked, labels, top_k=2)]
    assert found == ["c", "d"]
    cut_first = [d for d in ranked[:2] if can_read(labels, d)]
    assert cut_first == []  # the wrong order finds nothing


def test_large_input_and_zero():
    ranked = [doc(str(i), "public") for i in range(200_000)]
    assert len(search(ranked, frozenset({"public"}), 5)) == 5
    assert search(ranked, frozenset({"public"}), 0) == []
