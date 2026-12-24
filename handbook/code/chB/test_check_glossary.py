"""The glossary keeps its rules."""
from check_glossary import chapter_text, entries, problems


def test_size():
    assert 180 <= len(entries()) <= 260


def test_no_problems():
    assert problems() == []


def test_words_with_two_meanings_have_two_lines():
    firsts = [term.split(" (")[0] for _, term, _, _ in entries()]
    twice = {word for word in firsts if firsts.count(word) == 2}
    assert twice == {"DPO", "Fan-out", "Guardrail", "Scope"}


def test_dpo_is_explained_in_chapter_13():
    assert "data protection officer (dpo)" in chapter_text("13")
