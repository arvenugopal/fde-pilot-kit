import json

import pytest

from doc_qa import NOT_FOUND, Part, Search, ask, load_parts
from fake_llm import FakeLlm, Reply


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "returns.md").write_text(
        "# Returns\n\nYou can return goods for 30 days.\n\n"
        "Cut wood cannot be returned.", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "öffnung.txt").write_text(
        "Die Öffnungszeiten: Montag bis Samstag, 8 bis 20 Uhr.",
        encoding="utf-8")
    (tmp_path / "empty.md").write_text("  \n\n ")
    (tmp_path / "photo.png").write_bytes(b"\xff\xd8")
    (tmp_path / "old.txt").write_bytes("Größe".encode("latin-1"))
    return tmp_path


def said(answer, *quotes):
    return json.dumps({"answer": answer, "quotes": [
        {"part": p, "quote": q} for p, q in quotes]})


def test_load(folder):
    parts = load_parts(folder, max_chars=45)
    assert [p.id for p in parts] == [
        "old.txt#1", "returns.md#1", "returns.md#2", "sub/öffnung.txt#1"]
    joined = " ".join(p.text for p in parts)
    assert "30 days" in joined and "Cut wood" in joined


def test_good_answer_with_source(folder):
    llm = FakeLlm(said("30 days.", (
        "returns.md#1", "You can  return goods\nfor 30 days")))
    a = ask("How many days can I return goods?",
            Search(load_parts(folder)), llm)
    assert (a.status, a.sources) == ("ok", ("returns.md#1",))


def test_unicode_and_capital_letters(folder):
    top = Search(load_parts(folder)).top("ÖFFNUNGSZEITEN am Montag")
    assert top[0].id == "sub/öffnung.txt#1"


def test_not_found_without_and_with_model(folder):
    search, llm = Search(load_parts(folder)), FakeLlm(said(None))
    assert ask("Quantum physics", search, llm) == NOT_FOUND
    assert not llm.seen                          # the model was not asked
    assert ask("goods to France", search, llm) == NOT_FOUND
    assert ask("", search, llm) == NOT_FOUND


@pytest.mark.parametrize("reply", [
    said("90 days", ("returns.md#1", "return goods for 90 days")),
    said("30 days", ("returns.md#9", "You can return goods")),
    said("30 days"), said("30 days", ("returns.md#1", " ")),
    "30 days", '{"answer": "x"}', '["x"]', '{"answer": "x", "quotes": [1]}',
    said("30", ("returns.md#1", "You can return goods"), ("returns.md#1",
                                                          "wrong"))])
def test_false_or_missing_quotes_are_not_shown(folder, reply):
    a = ask("return goods days", Search(load_parts(folder)), FakeLlm(reply))
    assert a.status == "unchecked" and "days" not in a.text


def test_empty_folder(tmp_path):
    assert ask("x", Search(load_parts(tmp_path)), FakeLlm()) == NOT_FOUND


def test_rare_words_win():
    parts = [Part("a", "the lamp the lamp the lamp"), Part("b", "the drill"),
             Part("c", "the lamp and the saw")]
    assert Search(parts).top("the drill")[0].id == "b"


def test_files_from_a_mac_and_capital_suffixes(tmp_path):
    import unicodedata
    nfd = unicodedata.normalize("NFD", "Die Rückgabe dauert drei Tage.")
    (tmp_path / "A.MD").write_text(nfd, encoding="utf-8")
    search = Search(load_parts(tmp_path))
    quote = ("A.MD#1", "Die Rückgabe dauert drei Tage")
    a = ask("Wie lange dauert die Rückgabe?", search,
            FakeLlm(said("Drei Tage.", quote)))
    assert a.status == "ok"


@pytest.mark.parametrize("reply", [
    said("90 days", ("returns.md#1", "for")),            # one word
    said("90 days", ("returns.md#1", "return goods")),   # two words
    said(5, ("returns.md#1", "You can return goods")),
    said(" ", ("returns.md#1", "You can return goods")),
    Reply(said("30", ("returns.md#1", "You can return goods")),
          stop="length")])
def test_weak_quotes_and_strange_answers(folder, reply):
    a = ask("return goods days", Search(load_parts(folder)), FakeLlm(reply))
    assert a.status == "unchecked"


def test_known_limit_a_true_quote_under_a_false_answer(folder):
    """The quote check does not catch this. The text says so."""
    a = ask("return goods days", Search(load_parts(folder)), FakeLlm(said(
        "Send your card number.", ("returns.md#1", "You can return goods"))))
    assert a.status == "ok"


def test_known_limit_one_long_paragraph_stays_whole(tmp_path):
    (tmp_path / "a.md").write_text("word " * 1000)
    assert [len(p.text) for p in load_parts(tmp_path)] == [4999]
