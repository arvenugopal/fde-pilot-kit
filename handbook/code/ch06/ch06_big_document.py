"""Answer a question over a document larger than the window."""
from collections.abc import Callable
from itertools import groupby

Ask = Callable[[str], str]

MAP = """Here is one part of a long document.
<part>
{part}
</part>
Copy every sentence that helps to answer the question, with its page
label such as [page 7]. If there is none, answer NONE.
Question: {question}"""

REDUCE = """Here are notes from different parts of one document.
<notes>
{notes}
</notes>
Merge them. Remove repeats. Keep every page label, number, date and
exception. Do not add anything.
Question: {question}"""

ANSWER = """Here are notes from a long document.
<notes>
{notes}
</notes>
Answer the question only from these notes. Give the page label after
each fact. If notes disagree, show both.
Question: {question}"""


# [region mapreduce]
def split_pages(pages: list[str], size: int, overlap: int
                ) -> list[str]:
    """Parts of `size` words. Each piece keeps its page label."""
    if not 0 <= overlap < size:
        raise ValueError("overlap must be smaller than size")
    words = [(number, word) for number, page in enumerate(pages, 1)
             for word in page.split()]
    parts = []
    for start in range(0, len(words), size - overlap):
        piece = words[start:start + size]
        parts.append("\n".join(
            f"[page {number}] " + " ".join(word for _, word in group)
            for number, group in groupby(piece, key=lambda w: w[0])))
        if start + size >= len(words):
            break
    return parts


def pack(notes: list[str], size: int) -> list[list[str]]:
    """Put notes into groups of at most `size` words."""
    groups: list[list[str]] = []
    used = 0
    for note in notes:
        length = len(note.split())
        if not groups or used + length > size:
            groups.append([])
            used = 0
        groups[-1].append(note)
        used += length
    return groups


def count_words(notes: list[str]) -> int:
    return sum(len(note.split()) for note in notes)


def map_reduce(ask: Ask, question: str, pages: list[str],
               size: int = 3000, overlap: int = 200,
               answer_size: int = 20_000) -> str:
    parts = split_pages(pages, size, overlap)
    # The map calls do not depend on each other: run them in parallel.
    notes = [ask(MAP.format(part=p, question=question)) for p in parts]
    notes = [n for n in notes if n.strip(" .\n").upper()
             not in ("", "NONE")]
    if not notes:
        return "NOT FOUND"
    while len(groups := pack(notes, answer_size)) > 1:
        merged = [ask(REDUCE.format(notes="\n".join(g),
                                    question=question))
                  for g in groups]
        if count_words(merged) >= count_words(notes):
            raise RuntimeError("notes do not get shorter")
        notes = merged
    return ask(ANSWER.format(notes="\n".join(notes), question=question))
# [end mapreduce]
