"""Finds the first step of the pipeline that lost the answer."""
from collections import Counter
from dataclasses import dataclass


# [region diagnose]
@dataclass(frozen=True)
class Trace:
    evidence: str               # the exact words that answer it
    original: tuple[str, ...]   # current source documents, by hand
    parsed: tuple[str, ...]     # text after parsing
    chunks: tuple[str, ...]     # what is in the index
    found: tuple[str, ...]      # first search step, for example 100
    in_prompt: tuple[str, ...]  # what the model really saw


def broken_step(trace: Trace) -> str:
    def has(texts: tuple[str, ...]) -> bool:
        want = " ".join(trace.evidence.split()).casefold()
        return any(want in " ".join(t.split()).casefold()
                   for t in texts)
    steps = [("1 not in the documents", trace.original),
             ("2 lost in parsing", trace.parsed),
             ("3 cut or not indexed", trace.chunks),
             ("4 not found by search", trace.found),
             ("5 lost in ranking", trace.in_prompt)]
    for name, texts in steps:
        if not has(texts):
            return name
    return "6 model had the text"


def report(traces: list[Trace]) -> list[tuple[str, int]]:
    return sorted(Counter(map(broken_step, traces)).items())
# [end diagnose]
