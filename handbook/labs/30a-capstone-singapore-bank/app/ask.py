"""Ask the policy assistant one question from the command line.

    python3 handbook/labs/30a-capstone-singapore-bank/app/ask.py \
        --role teller "How much is a second replacement card?"

Optional: --ollama rewrites the answer with a local model through
Ollama (http://localhost:11434). It only rephrases the cited passage.
The eval and the tests never use it.
"""

import argparse
import json
import os
import sys
import textwrap
import urllib.request
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB))
import evaluate  # noqa: E402


def ollama_rewrite(question, answer, model):
    prompt = ("Rewrite the answer in two plain sentences. Use only facts "
              "in the answer. Keep the [policy id] at the end.\n"
              f"Question: {question}\nAnswer: {answer}")
    body = json.dumps({"model": model, "stream": False, "messages": [
        {"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request("http://localhost:11434/api/chat",
                                 data=body, headers={
                                     "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)["message"]["content"].strip()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("question")
    p.add_argument("--role", default="teller")
    p.add_argument("--impl", default=os.environ.get("LAB", "solution"))
    p.add_argument("--ollama", action="store_true")
    args = p.parse_args()
    bot = evaluate.build(args.impl)
    result = bot.ask(args.question, args.role)
    if args.ollama and result["decision"] == "answer":
        model = os.environ.get("OLLAMA_MODEL", "llama3.2")
        result["answer"] = ollama_rewrite(args.question, result["answer"],
                                          model)
    print(textwrap.fill(result["answer"], 72))
    print("audit:")
    for key, value in bot.audit[-1].items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
