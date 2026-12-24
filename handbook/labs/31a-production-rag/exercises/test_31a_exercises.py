"""Tests for the six exercises. Starter by default, LAB=solution for the
worked answer."""


def test_lab1_chunk_words(lab):
    words = [str(i) for i in range(10)]
    parts = lab.chunk_words(words, 4, 1)
    assert parts[0] == ["0", "1", "2", "3"]
    assert parts[1][0] == "3"                 # one word of overlap
    assert parts[-1][-1] == "9"               # nothing is lost
    assert lab.chunk_words(["a", "b"], 4, 1) == [["a", "b"]]


def test_lab2_rrf(lab):
    assert lab.rrf_fuse([["a", "b", "c"], ["c", "b"]]) == ["c", "b", "a"]
    assert lab.rrf_fuse([["a", "b"], ["b", "a"], ["b"]])[0] == "b"
    assert lab.rrf_fuse([["x"], ["y"]]) == ["x", "y"]   # tie: by id


def test_lab3_citations(lab):
    assert lab.check_citations("Fact. [1]", 1) is True
    assert lab.check_citations("Fact [1]. More [2].", 2) is True
    assert lab.check_citations("Fact [1]. No source.", 2) is False
    assert lab.check_citations("Fact [3].", 2) is False
    assert lab.check_citations("", 2) is False


def test_lab4_mask(lab):
    out = lab.mask_pii("Mail a.b@kelapa.example or call +60 3-2788 1234, "
                       "ID 900101-14-5678.")
    assert out == "Mail [EMAIL] or call [PHONE], ID [NRIC]."
    assert lab.mask_pii("Limit MYR 2,000 in 30 days.") == \
        "Limit MYR 2,000 in 30 days."


def test_lab5_recall(lab):
    results = [["x", "a"], ["y", "z"], ["b"]]
    gold = [["a"], ["b"], ["b"]]
    assert abs(lab.recall_at_k(results, gold, 2) - 2 / 3) < 1e-9
    assert lab.recall_at_k(results, gold, 1) == 1 / 3


def test_lab6_token_bucket(lab):
    t = [0.0]
    bucket = lab.TokenBucket(2, 0.5, lambda: t[0])
    assert [bucket.allow() for _ in range(3)] == [True, True, False]
    t[0] = 1.0
    assert bucket.allow() is False            # only half a token
    t[0] = 2.0
    assert bucket.allow() is True
    t[0] = 100.0
    assert [bucket.allow() for _ in range(3)] == [True, True, False]
