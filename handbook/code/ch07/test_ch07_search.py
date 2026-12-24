import math
import random
from collections import Counter

import numpy as np
import pytest

from ch07_bm25 import BM25
from ch07_chunking import fixed_chunks, heading_chunks, sections
from ch07_fusion import rrf
from ch07_ivf import IVF
from ch07_topk import normalize, top_k
from ch07_vectors import SpellingVectors
from ch07_words import compound_parts, variants, words


# ---------- words ----------
def test_umlauts_written_in_three_ways_are_the_same_word():
    one, two, three = "Rückgabe", "Ru\u0308ckgabe", "RUECKGABE"
    assert words(one) == words(two) == words(three) == ["rueckgabe"]
    assert words("Straße") == words("STRASSE")


def test_codes_and_numbers_stay_whole():
    assert words("Code E-21: 1.500 Euro!") == [
        "code", "e-21", "1.500", "euro"]
    assert words("") == [] and words(" ... ") == []


def test_compounds():
    known = {"akku", "garantie", "transport", "kosten", "schaden"}
    assert compound_parts("akkugarantie", known) == ["akku", "garantie"]
    assert compound_parts("transportskosten", known) == [
        "transport", "kosten"]
    assert compound_parts("akkutransportkosten", known) == [
        "akku", "transport", "kosten"]
    assert compound_parts("garantie", known) == []
    assert compound_parts("fahrrad", known) == []


def test_hyphen_words_codes_and_numbers():
    known = {"akku", "garantie"}
    assert variants("akku-garantie", known) == [
        "akkugarantie", "akku", "garantie"]
    assert variants("e-21", known) == ["e21"]
    assert variants("1.500", known) == ["1500"]
    assert variants("helm", known) == []
    assert compound_parts("a" * 5000 + "b", {"aaaa", "aaaaa"}) == []


# [region test_forms]
@pytest.mark.parametrize("text,question,found", [
    ("E-Bike-Akku laden", "Akku", True),
    ("Die Akku-Garantie gilt 2 Jahre", "Garantie", True),
    ("Fehler E-21", "E21", True), ("Fehler E21", "E-21", True),
    ("Preis 1.500 Euro", "1500", True),
    ("Fehler E-21", "E 21", False)])               # known gap
def test_other_ways_to_write_a_word(text, question, found):
    index = BM25([text, "Helm"])
    assert index.search(question, 5) == ([0] if found else [])
# [end test_forms]


# ---------- chunking ----------
def test_fixed_chunks_keep_every_word():
    rng = random.Random(3)
    for _ in range(300):
        text = [str(i) for i in range(rng.randint(0, 60))]
        size = rng.randint(1, 15)
        overlap = rng.randint(0, size - 1)
        chunks = fixed_chunks("d", " ".join(text), size, overlap)
        seen = [w for c in chunks for w in c.text.split()]
        assert set(seen) == set(text)
        assert all(len(c.text.split()) <= size for c in chunks)
        if overlap == 0:
            assert seen == text
    with pytest.raises(ValueError):
        fixed_chunks("d", "a b", 5, 5)


DOC = """# Shop

Intro text.

## Prices

| Item | Euro |
|---|---|
| Lamp | 20 |

Second paragraph here.

## Empty

## Hours

Open all day."""


def test_heading_chunks():
    chunks = heading_chunks("d", DOC, size=12)
    assert [c.text.split("\n")[0] for c in chunks] == [
        "Shop", "Shop > Prices", "Shop > Prices", "Shop > Hours"]
    assert "| Item | Euro |\n|---|---|\n| Lamp | 20 |" in chunks[1].text
    big = heading_chunks("d", DOC, size=500)
    assert len(big) == 3 and "Second paragraph" in big[1].text
    assert heading_chunks("d", "") == []
    assert heading_chunks("d", "no heading")[0].text == "\nno heading"


def test_text_directly_under_a_heading_is_kept():
    text = "# Guide\n\n## Returns\nYou have 30 days.\n\n## Akku\nTwo."
    chunks = heading_chunks("d", text)
    assert [c.text for c in chunks] == [
        "Guide > Returns\nYou have 30 days.", "Guide > Akku\nTwo."]


def test_no_word_is_lost_with_or_without_empty_lines():
    rng = random.Random(8)
    for _ in range(300):
        lines, expected = ["# Title"], []
        for i in range(rng.randint(1, 8)):
            lines.append(rng.choice(["", "", f"## Head {i}", f"w{i} x{i}"]))
            if lines[-1].startswith("w"):
                expected += lines[-1].split()
        body = " ".join(" ".join(paragraphs) for _, paragraphs
                        in sections("\n".join(lines))).split()
        assert [w for w in body if w[0] in "wx"] == expected


def test_heading_chunks_lose_no_paragraph():
    body = [p for _, ps in sections(DOC) for p in ps]
    joined = "\n".join(c.text for c in heading_chunks("d", DOC, 3))
    assert all(p in joined for p in body)


# ---------- bm25 ----------
# [region slowbm25]
def slow_bm25(texts, query, k1=1.2, b=0.75):
    """The formula, written down directly. Slow, but easy to check."""
    docs = [words(t) for t in texts]
    average = sum(map(len, docs)) / len(docs)
    result = []
    for doc in docs:
        score = 0.0
        for word in set(words(query)):
            n = sum(word in d for d in docs)
            idf = math.log(1 + (len(docs) - n + 0.5) / (n + 0.5))
            count = doc.count(word)
            limit = k1 * (1 - b + b * len(doc) / average)
            score += idf * count * (k1 + 1) / (count + limit)
        result.append(score)
    return result
# [end slowbm25]


def test_bm25_equals_the_plain_formula():
    rng = random.Random(5)
    vocabulary = [f"wort{c}" for c in "abcdefghij"]
    for _ in range(200):
        texts = [" ".join(rng.choices(vocabulary, k=rng.randint(1, 12)))
                 for _ in range(rng.randint(1, 8))]
        query = " ".join(rng.choices(vocabulary + ["fremd"], k=3))
        fast = BM25(texts, add_variants=False).scores(query)
        for row, want in enumerate(slow_bm25(texts, query)):
            assert fast.get(row, 0.0) == pytest.approx(want)


def test_bm25_edges():
    assert BM25([]).search("a", 5) == []
    index = BM25(["", "akku garantie", "akku"])
    assert index.search("", 5) == []
    assert index.search("fremd", 5) == []
    assert index.search("Akkugarantie", 5)[0] == 1
    assert index.search("akku", 5, allowed={2}) == [2]
    assert index.search("akku", 5, allowed=set()) == []


def test_repeating_a_word_helps_less_and_less():
    index = BM25(["x " * n + "y " * (50 - n) for n in (1, 2, 3, 50)])
    s = index.scores("x")
    assert s[1] - s[0] > s[2] - s[1] > 0


# ---------- vectors ----------
def test_spelling_vectors():
    v = SpellingVectors(["Helmets cannot be returned", "Akku laden", ""])
    assert v.search("helmet", 1) == [0]
    assert v.search("qqqq", 5) == [] or v.search("qqqq", 5)[0] >= 0
    assert np.allclose(np.linalg.norm(v.matrix[:2], axis=1), 1)
    assert np.all(v.matrix[2] == 0)
    assert v.search("akku", 3, allowed={0}) != [1]


# ---------- fusion ----------
# [region test_rrf]
def test_rrf_rewards_agreement():
    keyword, meaning = ["a", "b", "c"], ["d", "b", "e"]
    result = rrf([keyword, meaning])
    assert result[0] == ("b", pytest.approx(1 / 62 + 1 / 62))
    assert [item for item, _ in result][1:3] == ["a", "d"]
# [end test_rrf]


def test_rrf_edges():
    assert rrf([]) == [] and rrf([[], []]) == []
    assert rrf([["a", "a", "b"]]) == [("a", 1 / 61), ("b", 1 / 62)]


# ---------- top k ----------
# [region test_topk]
def test_top_k_equals_a_full_sort():
    rng = np.random.default_rng(0)
    for rows in (0, 1, 7, 100, 1001):
        vectors = rng.normal(size=(rows, 8)).astype(np.float32)
        query = rng.normal(size=8).astype(np.float32)
        for k in (1, 5, 200):
            for block in (1, 13, 5000):
                found, scores = top_k(vectors, query, k, block)
                want = np.sort(vectors @ query)[::-1][:k]
                assert np.allclose(scores, want, atol=1e-5)
                assert len(set(found)) == min(k, rows)
# [end test_topk]


def test_top_k_reads_a_file_larger_than_one_block(tmp_path):
    rng = np.random.default_rng(1)
    data = normalize(rng.normal(size=(5000, 16))).astype(np.float32)
    np.save(tmp_path / "v.npy", data)
    on_disk = np.load(tmp_path / "v.npy", mmap_mode="r")
    rows, scores = top_k(on_disk, data[1234], 3, block_rows=700)
    assert rows[0] == 1234 and scores[0] == pytest.approx(1, abs=1e-5)


def test_top_k_keeps_32_bit_numbers():
    """A 64-bit question would copy each block at double size."""
    vectors = np.eye(3, dtype=np.float32)
    _, scores = top_k(vectors, np.array([0.1, 0.2, 0.3]), 2)
    assert scores.dtype == np.float32


def test_top_k_ties_and_bad_k():
    same = np.ones((10, 2), dtype=np.float32)
    rows, _ = top_k(same, np.ones(2, dtype=np.float32), 20)
    assert list(rows) == list(range(10))
    with pytest.raises(ValueError):
        top_k(same, np.ones(2), 0)


def test_normalize_makes_dot_product_equal_cosine():
    a, b = np.array([3.0, 4.0]), np.array([4.0, 3.0])
    assert normalize(a) @ normalize(b) == pytest.approx(0.96)
    assert np.all(normalize(np.zeros((1, 3))) == 0)


# ---------- ivf ----------
def test_ivf_with_all_groups_is_exact_and_fewer_is_cheaper():
    rng = np.random.default_rng(2)
    data = normalize(rng.normal(size=(2000, 8))).astype(np.float32)
    index = IVF(data, lists=20)
    assert sum(map(len, index.lists)) == 2000
    recalls = []
    for probes in (1, 5, 20):
        good = 0
        for query in data[:50]:
            rows, read = index.search(query, 10, probes)
            good += len(set(rows) & set(top_k(data, query, 10)[0]))
            assert read <= 2000
        recalls.append(good / 500)
    assert recalls[0] < recalls[1] < recalls[2] == 1.0
    assert Counter(np.concatenate(index.lists)).most_common(1)[0][1] == 1
