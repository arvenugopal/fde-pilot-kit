"""Compares chunking and search methods on the small document set."""
from dataclasses import dataclass
from pathlib import Path

from ch07_bm25 import BM25
from ch07_chunking import Chunk, fixed_chunks, heading_chunks
from ch07_fusion import rrf
from ch07_vectors import SpellingVectors

HERE = Path(__file__).parent


@dataclass(frozen=True)
class Question:
    text: str
    doc: str
    evidence: tuple[str, ...]


def squeeze(text: str) -> str:
    return " ".join(text.split())


def load_docs() -> dict[str, str]:
    docs = {}
    for path in sorted((HERE / "corpus").glob("*.md")):
        docs[path.stem] = path.read_text("utf-8").split("---\n", 2)[2]
    return docs


def load_questions() -> list[Question]:
    result = []
    for line in (HERE / "questions.txt").read_text("utf-8").splitlines():
        if line and not line.startswith("#"):
            text, doc, evidence = line.split(" | ", 2)
            parts = tuple(squeeze(e) for e in evidence.split("&&"))
            result.append(Question(text, doc, parts))
    return result


# [region compare]
def useful(chunk: Chunk, question: Question) -> bool:
    """The chunk contains the full evidence, not only half of it."""
    text = squeeze(chunk.text)
    return chunk.doc == question.doc and all(
        part in text for part in question.evidence)


def score(chunks: list[Chunk], search, questions: list[Question],
          budget: int) -> tuple[float, float]:
    """Share of questions with useful text inside a word budget,
    and the mean reciprocal rank (first 10 results)."""
    hits, ranks = 0, 0.0
    for question in questions:
        used, found = 0, False
        for rank, row in enumerate(search(question.text, 10), 1):
            used += len(chunks[row].text.split())
            if useful(chunks[row], question):
                ranks += 1 / rank
                found = used <= budget
                break
        hits += found
    return hits / len(questions), ranks / len(questions)
# [end compare]


def chunkings(docs: dict[str, str]) -> dict[str, list[Chunk]]:
    def every(cut) -> list[Chunk]:
        return [c for name, text in docs.items() for c in cut(name, text)]
    return {
        "60 words": every(lambda n, t: fixed_chunks(n, t, 60)),
        "60 words, overlap 15":
            every(lambda n, t: fixed_chunks(n, t, 60, 15)),
        "150 words": every(lambda n, t: fixed_chunks(n, t, 150)),
        "sections":
            every(lambda n, t: heading_chunks(n, t, with_path=False)),
        "sections + title": every(heading_chunks),
    }


def searches(chunks: list[Chunk]) -> dict:
    texts = [c.text for c in chunks]
    bm25, spelling = BM25(texts), SpellingVectors(texts)
    simple = BM25(texts, add_variants=False)

    def hybrid(query: str, k: int) -> list[int]:
        lists = [bm25.search(query, 20), spelling.search(query, 20)]
        return [row for row, _ in rrf(lists)][:k]
    return {"bm25, plain": simple.search, "bm25": bm25.search,
            "spelling": spelling.search, "hybrid": hybrid}


def main(budget: int = 150) -> None:
    docs, questions = load_docs(), load_questions()
    total = sum(len(t.split()) for t in docs.values())
    print(f"{len(docs)} documents, {total} words, "
          f"{len(questions)} questions, budget {budget} words")
    print(f"{'chunking':<22}{'chunks':>7}{'stored':>8}{'cut':>5}"
          f"{'bm25':>7}{'spell':>7}{'hybrid':>8}{'MRR':>6}")
    for name, chunks in chunkings(docs).items():
        found = {m: score(chunks, s, questions, budget)
                 for m, s in searches(chunks).items()}
        stored = sum(len(c.text.split()) for c in chunks)
        cut = sum(not any(useful(c, q) for c in chunks)
                  for q in questions)
        print(f"{name:<22}{len(chunks):>7}{stored:>8}{cut:>5}"
              f"{found['bm25'][0]:>7.0%}{found['spelling'][0]:>7.0%}"
              f"{found['hybrid'][0]:>8.0%}{found['hybrid'][1]:>6.2f}")


if __name__ == "__main__":
    main()
