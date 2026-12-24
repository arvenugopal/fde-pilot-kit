"""Turn login groups into the document labels a user may read."""
from collections.abc import Iterable, Mapping
from dataclasses import dataclass


# [region access]
@dataclass(frozen=True)
class Document:
    doc_id: str
    labels: frozenset[str]  # one matching label is enough to read


# Agreed with the customer, reviewed like code.
GROUP_TO_LABELS: dict[str, frozenset[str]] = {
    "all-staff": frozenset({"public"}),
    "finance-emea": frozenset({"finance"}),
    "legal": frozenset({"contracts", "finance"}),
}


def readable_labels(
    groups: Iterable[str],
    mapping: Mapping[str, frozenset[str]] = GROUP_TO_LABELS,
) -> frozenset[str]:
    """Unknown groups give nothing. No groups give nothing."""
    labels: set[str] = set()
    for group in groups:
        labels |= mapping.get(group, frozenset())
    return frozenset(labels)


def can_read(labels: frozenset[str], doc: Document) -> bool:
    """A document without labels is closed, not open."""
    return bool(labels & doc.labels)
# [end access]


# [region search]
def search(ranked: Iterable[Document], labels: frozenset[str],
           top_k: int) -> list[Document]:
    """Filter first, then cut to top_k. Never the other way round."""
    hits: list[Document] = []
    for doc in ranked:  # best match first
        if len(hits) >= top_k:
            break
        if can_read(labels, doc):
            hits.append(doc)
    return hits
# [end search]
