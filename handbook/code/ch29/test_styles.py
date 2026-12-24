"""Tests for mock interview 2. Random cases use a slow reference."""
import random

import pytest

from styles import (Editor, Segment, from_utf16, merge, set_style, split_at,
                    toggle)

B = frozenset({"bold"})
R = frozenset({"risk"})
BR = B | R
NONE: frozenset[str] = frozenset()


def show(segments):
    return [(s.text, "+".join(sorted(s.styles))) for s in segments]


# [region test1]
def test_merge():
    a = [Segment("no ", B), Segment("", NONE), Segment("refund", B),
         Segment(" after 30 days")]
    assert merge(a) == [Segment("no refund", B),
                        Segment(" after 30 days")]
    assert merge([]) == []
    assert merge([Segment("", B)]) == []
# [end test1]


def test_merge_keeps_different_styles():
    a = [Segment("a", B), Segment("b", R), Segment("c", BR), Segment("d", BR)]
    assert show(merge(a)) == [("a", "bold"), ("b", "risk"),
                              ("cd", "bold+risk")]


def test_merge_does_not_change_its_input():
    a = [Segment("a", B), Segment("b", B)]
    merge(a)
    assert a == [Segment("a", B), Segment("b", B)]


# [region test2]
def test_set_style():
    text = [Segment("abcdef")]
    one = set_style(text, 2, 4, "bold", on=True)
    assert show(one) == [("ab", ""), ("cd", "bold"), ("ef", "")]
    two = set_style(one, 3, 6, "risk", on=True)
    assert show(two) == [("ab", ""), ("c", "bold"),
                         ("d", "bold+risk"), ("ef", "risk")]
    back = set_style(one, 0, 6, "bold", on=False)
    assert back == text  # one segment again, not three
# [end test2]


def test_set_style_edges():
    text = [Segment("abc")]
    assert set_style(text, 1, 1, "bold", on=True) == text
    assert set_style(text, 3, 3, "bold", on=True) == text
    assert show(set_style(text, 0, 3, "bold", on=True)) == [("abc", "bold")]
    assert set_style([], 0, 0, "bold", on=True) == []
    assert set_style(text, 0, 3, "bold", on=False) == text
    for start, end in [(-1, 2), (2, 1), (0, 4), (4, 4)]:
        with pytest.raises(ValueError):
            set_style(text, start, end, "bold", on=True)


def test_split_at():
    text = [Segment("ab"), Segment("cd", B)]
    assert split_at(text, 2) == text
    assert split_at(text, 0) == text and split_at(text, 4) == text
    assert show(split_at(text, 3)) == [("ab", ""), ("c", "bold"),
                                       ("d", "bold")]


# [region test3]
def test_toggle_of_a_mixed_range():
    half = [Segment("ab", B), Segment("cd")]
    on = toggle(half, 0, 4, "bold")
    assert show(on) == [("abcd", "bold")]    # not all on: switch on
    off = toggle(on, 0, 4, "bold")
    assert show(off) == [("abcd", "")]       # all on: switch off
    assert off != half  # so a second click is not an undo
# [end test3]


def test_toggle_edges():
    text = [Segment("ab", B), Segment("cd")]
    assert toggle(text, 2, 2, "bold") == text
    assert toggle(text, 0, 2, "bold") == [Segment("abcd")]
    assert toggle([], 0, 0, "bold") == []
    with pytest.raises(ValueError):
        toggle(text, 0, 5, "bold")
    with pytest.raises(ValueError):
        toggle(text, 3, 2, "bold")


def test_editor_undo_and_redo():
    ed = Editor("abcd")
    assert ed.undo() is False and ed.redo() is False
    ed.toggle(0, 2, "bold")
    half = ed.segments
    ed.toggle(0, 4, "bold")
    assert ed.undo() is True
    assert ed.segments == half
    assert ed.redo() is True
    assert show(ed.segments) == [("abcd", "bold")]
    ed.undo()
    ed.toggle(3, 4, "risk")      # a new action
    assert ed.redo() is False    # the old future is gone
    ed.toggle(1, 1, "bold")      # changes nothing
    ed.undo()
    assert ed.segments == half


def test_editor_with_empty_text():
    ed = Editor("")
    ed.toggle(0, 0, "bold")
    assert ed.segments == [] and ed.undo() is False


# [region random]
def slow_toggle(chars, start, end, style):
    """Reference: one set of styles for each single character."""
    part = chars[start:end]
    all_on = all(style in styles for _, styles in part)
    for _, styles in part:
        (styles.discard if all_on else styles.add)(style)


def test_random_against_reference():
    rng = random.Random(7)
    for _ in range(500):
        text = "".join(rng.choices("ab ü😀", k=rng.randint(0, 12)))
        chars = [(c, set()) for c in text]
        segments = merge([Segment(text)])
        for _ in range(12):
            start, end = sorted(rng.choices(range(len(text) + 1), k=2))
            style = rng.choice(["bold", "risk", "link"])
            slow_toggle(chars, start, end, style)
            segments = toggle(segments, start, end, style)
            flat = [(c, set(s.styles)) for s in segments for c in s.text]
            assert flat == chars
            assert merge(segments) == segments  # already joined
# [end random]


def test_random_set_style_against_reference():
    rng = random.Random(11)
    for _ in range(500):
        text = "".join(rng.choices("xyz", k=rng.randint(1, 15)))
        chars = [(c, set()) for c in text]
        segments = [Segment(text)]
        for _ in range(10):
            start, end = sorted(rng.choices(range(len(text) + 1), k=2))
            style, on = rng.choice(["bold", "risk"]), rng.random() < 0.6
            for _, styles in chars[start:end]:
                (styles.add if on else styles.discard)(style)
            segments = set_style(segments, start, end, style, on)
            assert [(c, set(s.styles)) for s in segments
                    for c in s.text] == chars
            assert all(s.text for s in segments)


def test_random_undo_goes_back_to_the_start():
    rng = random.Random(3)
    for _ in range(200):
        ed = Editor("hello world")
        states = [ed.segments]
        for _ in range(15):
            start, end = sorted(rng.choices(range(12), k=2))
            before = ed.segments
            ed.toggle(start, end, rng.choice(["bold", "risk"]))
            if ed.segments != before:
                states.append(ed.segments)
        for old in reversed(states[:-1]):
            assert ed.undo() and ed.segments == old
        assert ed.undo() is False
        for new in states[1:]:
            assert ed.redo() and ed.segments == new
        assert ed.redo() is False


# [region testutf]
def test_offsets_from_the_browser():
    text = "😀 ok"
    assert len(text) == 4  # JavaScript says 5
    assert from_utf16(text, 3) == 2 and text[2:] == "ok"
    with pytest.raises(UnicodeDecodeError):
        from_utf16(text, 1)  # inside the emoji
# [end testutf]


def test_offsets_edges():
    assert from_utf16("", 0) == 0
    assert from_utf16("abc", 3) == 3
    for bad in (-1, 4):
        with pytest.raises(ValueError):
            from_utf16("abc", bad)


@pytest.mark.parametrize("sign, points, units", [
    ("\u2764", 1, 1),                                   # heart
    ("\U0001F600", 1, 2),                               # smiling face
    ("\U0001F1E9\U0001F1EA", 2, 4),                     # flag
    ("\U0001F44D\U0001F3FD", 2, 4),                     # skin tone
    ("\U0001F468\u200d\U0001F469\u200d\U0001F467", 5, 8),  # family
])
def test_emojis_move_the_offset_by_different_steps(sign, points, units):
    assert len(sign) == points
    assert len(sign.encode("utf-16-le")) // 2 == units
    assert from_utf16(sign + "ok", units) == points


def test_both_unicode_errors_are_value_errors():
    with pytest.raises(UnicodeEncodeError):
        from_utf16("\ud83d", 1)   # a text with half an emoji
    assert issubclass(UnicodeEncodeError, ValueError)
    assert issubclass(UnicodeDecodeError, ValueError)
