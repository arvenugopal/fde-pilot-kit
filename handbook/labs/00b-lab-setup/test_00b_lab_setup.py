"""Tests for the tiny model client. No network, no Ollama needed."""

import pytest

CONTEXT = ("Refunds are paid within 10 working days. "
           "Shipping inside Singapore is free above 50 dollars. "
           "Our help desk opens at 9 in the morning.")


def test_fake_model_picks_best_sentence(lab):
    model = lab.FakeModel()
    answer = model.answer("How fast are refunds paid?", CONTEXT)
    assert answer == "Refunds are paid within 10 working days."


def test_fake_model_says_i_dont_know(lab):
    model = lab.FakeModel()
    assert model.answer("Who is the prime minister?", CONTEXT) == (
        "I don't know")


def test_fake_model_is_deterministic(lab):
    model = lab.FakeModel()
    first = model.answer("Is shipping free in Singapore?", CONTEXT)
    assert first == model.answer("Is shipping free in Singapore?", CONTEXT)
    assert first.startswith("Shipping inside Singapore")


def test_fake_model_tie_keeps_first(lab):
    context = "Blue cars are fast. Blue boats are slow."
    assert lab.FakeModel().answer("blue?", context) == "Blue cars are fast."


def test_build_ollama_request(lab):
    messages = [{"role": "user", "content": "hi"}]
    body = lab.build_ollama_request("llama3.2:1b", messages)
    assert body["model"] == "llama3.2:1b"
    assert body["messages"] == messages
    assert body["stream"] is False
    assert body["options"]["temperature"] == 0


def test_parse_ollama_response(lab):
    reply = {"model": "llama3.2:1b",
             "message": {"role": "assistant", "content": " 10 days. \n"},
             "done": True}
    assert lab.parse_ollama_response(reply) == "10 days."


def test_parse_ollama_error(lab):
    with pytest.raises(ValueError):
        lab.parse_ollama_response({"error": "model not found"})
    with pytest.raises(ValueError):
        lab.parse_ollama_response({"done": True})


def test_ask_uses_fake_model_without_env(lab, monkeypatch):
    monkeypatch.delenv("OLLAMA_MODEL", raising=False)
    answer = lab.ask("When does the help desk open?", CONTEXT)
    assert answer == "Our help desk opens at 9 in the morning."


def test_ask_uses_given_model(lab):
    class Echo:
        def answer(self, question, context):
            return "echo: " + question

    assert lab.ask("ping", CONTEXT, model=Echo()) == "echo: ping"
