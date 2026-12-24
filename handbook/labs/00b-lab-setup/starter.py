"""Starter: your exercise. solution.py has the answer.

Lab: a tiny model client that works with no model installed.

The labs use FakeModel by default. It needs nothing but Python.
If you set OLLAMA_MODEL (for example llama3.2:1b) and Ollama runs,
ask() sends the same question to your local model instead.

    python3 handbook/labs/00b-lab-setup/solution.py
    OLLAMA_MODEL=llama3.2:1b python3 handbook/labs/00b-lab-setup/solution.py
"""

import json
import os
import re
import sys
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/chat"
STOP_WORDS = {
    "a", "an", "and", "are", "can", "do", "does", "for", "how", "i", "in",
    "is", "it", "my", "of", "on", "or", "the", "to", "what", "when",
    "where", "which", "who", "why", "with", "you",
}


def words(text):
    """Lower-case words, without stop words. 'Paid?' -> {'paid'}."""
    return {w for w in re.findall(r"[a-z0-9]+", text.lower())
            if w not in STOP_WORDS}


def sentences(text):
    """Split a context into sentences at . ! or ?"""
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p]


# [region fake]
class FakeModel:
    """A pretend model. Same input, same answer, every time.

    It picks the context sentence that shares the most words with
    the question. With no shared word it says "I don't know".
    """

    name = "fake"

    def answer(self, question, context):
        # TODO: score each sentence of the context by len(words(question) &
        # words(sentence)). Return the sentence with the highest score (the
        # first one on a tie). Return "I don't know" when the best score is 0.
        raise NotImplementedError(
            "TODO answer: pick the sentence with most shared words")
# [end fake]


def build_messages(question, context):
    system = ("Answer only from the context. "
              "If the context does not say, answer: I don't know")
    user = f"Context:\n{context}\n\nQuestion: {question}"
    return [{"role": "system", "content": system},
            {"role": "user", "content": user}]


# [region ollama]
def build_ollama_request(model, messages):
    """The JSON body for POST /api/chat. One reply, not a stream."""
    # TODO: return a dict with model, messages, stream=False and
    # options={"temperature": 0}.
    raise NotImplementedError(
        "TODO build_ollama_request: return the JSON body as a dict")


def parse_ollama_response(data):
    """Take the answer text out of Ollama's JSON reply."""
    # TODO: return data["message"]["content"] without spaces at the ends.
    # Raise ValueError if data has an "error" key or no message.
    raise NotImplementedError(
        "TODO parse_ollama_response: read data[message][content]")
# [end ollama]


def call_ollama(model, messages, url=OLLAMA_URL, timeout=120):
    """Send one chat request to a local Ollama. Not used by the tests."""
    body = json.dumps(build_ollama_request(model, messages)).encode()
    request = urllib.request.Request(
        url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return parse_ollama_response(json.loads(response.read()))


# [region ask]
def ask(question, context, model=None):
    """Answer with `model`, or Ollama if OLLAMA_MODEL is set, or FakeModel."""
    if model is not None:
        return model.answer(question, context)
    ollama_model = os.environ.get("OLLAMA_MODEL")
    if ollama_model:
        return call_ollama(ollama_model, build_messages(question, context))
    return FakeModel().answer(question, context)
# [end ask]


CONTEXT = (
    "Staff get 14 days of paid annual leave. "
    "Sick leave needs a medical certificate after two days. "
    "The office opens at 8.30 in the morning."
)
QUESTIONS = [
    "How many days of annual leave do staff get?",
    "When does the office open?",
    "Who won the football match?",
]


def main():
    who = os.environ.get("OLLAMA_MODEL") or "FakeModel"
    print(f"Model: {who}")
    for question in QUESTIONS:
        print(f"Q: {question}")
        print(f"A: {ask(question, CONTEXT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
