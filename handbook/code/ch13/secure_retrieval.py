"""Retrieval that checks permissions before it ranks (Chapter 13)."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    user_id: str
    tenant: str
    groups: frozenset[str]


@dataclass(frozen=True)
class Acl:                      # access control list of one document
    tenant: str
    groups: frozenset[str]


# [region access]
def may_read(user: User, acl: Acl | None) -> bool:
    if acl is None:             # unknown document: say no
        return False
    same_tenant = acl.tenant == user.tenant
    return same_tenant and bool(acl.groups & user.groups)
# [end access]


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    text: str


def embed(text: str) -> Counter[str]:
    """A toy embedding: word counts. A real system calls a model."""
    return Counter(re.findall(r"\w+", text.lower()))


def similarity(a: Counter[str], b: Counter[str]) -> float:
    dot = sum(a[w] * b[w] for w in a)
    size = math.sqrt(sum(v * v for v in a.values()))
    size *= math.sqrt(sum(v * v for v in b.values()))
    return dot / size if size else 0.0


class Index:
    def __init__(self) -> None:
        self.chunks: dict[str, Chunk] = {}
        self.acls: dict[str, Acl] = {}   # one entry per document
        self.version = 0                 # grows with every change

    def add(self, doc_id: str, acl: Acl, texts: list[str]) -> None:
        self.delete(doc_id)              # an update replaces all chunks
        for i, text in enumerate(texts):
            cid = f"{doc_id}#{i}"
            self.chunks[cid] = Chunk(cid, doc_id, text)
        self.set_acl(doc_id, acl)

    def set_acl(self, doc_id: str, acl: Acl) -> None:
        self.acls[doc_id] = acl
        self.version += 1

    def delete(self, doc_id: str) -> None:
        self.acls.pop(doc_id, None)
        self.chunks = {k: c for k, c in self.chunks.items()
                       if c.doc_id != doc_id}
        self.version += 1

    def _rank(self, query: str, chunks: list[Chunk]) -> list[Chunk]:
        q = embed(query)
        scored = [(similarity(q, embed(c.text)), c) for c in chunks]
        hits = [(s, c) for s, c in scored if s > 0]
        hits.sort(key=lambda pair: (-pair[0], pair[1].chunk_id))
        return [c for _, c in hits]

    # [region search]
    def search(self, user: User, query: str, k: int = 3) -> list[Chunk]:
        """Right: filter first, then rank what is left."""
        allowed = [c for c in self.chunks.values()
                   if may_read(user, self.acls.get(c.doc_id))]
        return self._rank(query, allowed)[:k]

    def search_filter_late(
        self, user: User, query: str, k: int = 3
    ) -> list[Chunk]:
        """Wrong: rank everything, cut to k, then filter."""
        top = self._rank(query, list(self.chunks.values()))[:k]
        return [c for c in top
                if may_read(user, self.acls.get(c.doc_id))]
    # [end search]


class AnswerCache:
    """Never share an answer between two people by accident.

    The user id is always part of the key, because an answer can be
    personal ("my bonus"). That costs some cache hits and is safe.
    """

    def __init__(self) -> None:
        self._data: dict[tuple, str] = {}

    @staticmethod
    def key(user: User, index: Index, question: str) -> tuple:
        q = " ".join(question.lower().split())
        return (user.tenant, user.user_id, user.groups, index.version, q)

    def get(self, user: User, index: Index, q: str) -> str | None:
        return self._data.get(self.key(user, index, q))

    def put(self, user: User, index: Index, q: str, a: str) -> None:
        self._data[self.key(user, index, q)] = a


def demo() -> str:
    index = Index()
    staff = Acl("acme", frozenset({"staff"}))
    hr = Acl("acme", frozenset({"hr"}))
    for name in ("plan-a", "plan-b", "plan-c"):
        index.add(name, hr, [f"bonus {name}"])
    index.add("handbook", staff,
              ["The bonus is paid in March, see the staff handbook"])
    anna = User("anna", "acme", frozenset({"staff"}))
    lines = []
    late = [c.doc_id for c in index.search_filter_late(anna, "bonus")]
    early = [c.doc_id for c in index.search(anna, "bonus")]
    lines.append(f"filter after top-3:  {late}")
    lines.append(f"filter before top-3: {early}")
    index.set_acl("handbook", hr)
    after = [c.doc_id for c in index.search(anna, "bonus")]
    lines.append(f"after rights change: {after}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(demo())
