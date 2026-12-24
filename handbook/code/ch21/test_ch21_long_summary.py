import random
import re

import pytest

from fake_llm import Reply
from long_summary import split_text, summarise


def count(text):
    return len(re.findall(r"\w+|[^\w\s]", text))


class SmallWindow:
    """Refuses long prompts. Notes: every number, and the part mark."""

    def __init__(self, window, answer=None):
        self.window, self.answer, self.calls = window, answer, 0

    def chat(self, messages, tools=(), may_call=True):
        prompt = messages[0]["content"]
        assert count(prompt) <= self.window, "prompt is too long"
        self.calls += 1
        if self.answer:
            return self.answer
        body = prompt.split("\n\n", 1)[1]
        return Reply(" ".join(re.findall(r"X\d+", body)))


def text_with_facts(facts, noise=40):
    return "\n\n".join("word " * noise + f"X{i}" for i in range(facts))


def test_split_loses_nothing_and_keeps_the_limit():
    rng = random.Random(7)
    for _ in range(300):
        text = "\n\n".join(
            " ".join(rng.choice(["a", "über", "x.y", "42"])
                     for _ in range(rng.randrange(0, 60)))
            for _ in range(rng.randrange(1, 8)))
        parts = split_text(text, 25, count)
        assert all(0 < count(p) <= 25 for p in parts)
        assert "".join("".join(parts).split()) == "".join(text.split())
        assert [w for p in parts for w in p.split()] == text.split()


def test_an_amount_is_never_cut_in_two():
    text = "Total 1234567 EUR " * 50
    parts = split_text(text, 7, count)
    assert {w for p in parts for w in p.split()} == {
        "Total", "1234567", "EUR"}


def test_long_word_and_empty_text():
    assert split_text("", 5, count) == []
    parts = split_text("x" * 100, 10, len)
    assert "".join(parts) == "x" * 100 and max(map(len, parts)) <= 10
    with pytest.raises(ValueError):
        split_text("abc", 0, len)


def test_short_text_is_one_call():
    llm = SmallWindow(1000)
    assert summarise("X1 and X2", llm, count, 1000, 100) == "X1 X2"
    assert llm.calls == 1
    assert summarise(" \n\n ", llm, count, 1000, 100) == ""
    assert llm.calls == 1


@pytest.mark.parametrize("facts", [30, 200])
def test_long_text_keeps_every_fact(facts):
    llm = SmallWindow(300)
    out = summarise(text_with_facts(facts), llm, count, 300, reserve=60)
    assert out.split() == [f"X{i}" for i in range(facts)]


def test_no_endless_loop_and_no_cut_answers():
    long = text_with_facts(30)
    with pytest.raises(RuntimeError, match="not shorter"):
        summarise(long, SmallWindow(300, Reply("bla " * 900)), count, 300,
                  60)
    with pytest.raises(RuntimeError, match="cut"):
        summarise(long, SmallWindow(300, Reply("x", stop="length")), count,
                  300, 60)
    with pytest.raises(ValueError):
        summarise("a", SmallWindow(9), count, 100, 100)
