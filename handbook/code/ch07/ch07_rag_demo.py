"""Runs the small RAG with a fake model and prints what happens."""
from pathlib import Path

from ch07_mini_rag import Library, answer

HERE = Path(__file__).parent


def fake_model(prompt: str) -> str:
    """Prepared answers, so that we can test the code around it."""
    if "Helm" in prompt.split("Question:")[1]:
        return "Ein Helm kann mit Siegel zurück. [1] Sie haben 90 Tage."
    if "frame colour" in prompt:
        return "NOT FOUND"
    return "You can return it within 30 days of delivery. [1]"


if __name__ == "__main__":
    library = Library()
    report = library.sync(HERE / "corpus")
    print("new files:", len(report["new"]),
          "| chunks:", len(library.rows))
    for who, groups in (("customer", set()), ("sales", {"sales"})):
        hits = library.search("dealer discount in percent", groups, 3)
        print(f"{who:<9}->", ", ".join(name for name, _ in hits))
    for question in ("How long can I return a bicycle?",
                     "Which frame colour is best?",
                     "Kann ich einen Helm zurückgeben?"):
        result = answer(library, fake_model, question, set())
        print("\nQ:", question)
        print("A:", result.text)
        print("   sources:", result.sources or "-",
              "| problems:", result.problems or "-")
