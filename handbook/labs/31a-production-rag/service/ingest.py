"""Lab 1: read Markdown files, cut them into chunks, re-index by hash."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Chunk:
    chunk_id: str          # "<doc_id>#<n>"
    doc_id: str
    title: str
    heading: str           # "Title > Section"
    text: str              # heading path + passage, one line
    acl: frozenset[str]    # groups that may read it
    doc_hash: str


@dataclass(frozen=True)
class Document:
    doc_id: str
    title: str
    acl: frozenset[str]
    updated: str
    body: str
    doc_hash: str


class IngestError(ValueError):
    pass


def content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def parse_document(raw: str, fallback_id: str) -> Document:
    """Split YAML front matter from the Markdown body and check it."""
    raw = raw.replace("\r\n", "\n").lstrip("\ufeff")
    match = re.fullmatch(r"---\n(.*?)\n---\n(.*)", raw, re.S)
    if not match:
        raise IngestError(f"{fallback_id}: no front matter")
    meta = yaml.safe_load(match.group(1)) or {}
    acl = meta.get("acl")
    if not acl or not isinstance(acl, list):
        # No ACL means nobody may read it. Never default to "all".
        raise IngestError(f"{fallback_id}: acl list is missing")
    return Document(
        doc_id=str(meta.get("id", fallback_id)),
        title=str(meta.get("title", fallback_id)),
        acl=frozenset(str(g) for g in acl),
        updated=str(meta.get("updated", "")),
        body=match.group(2),
        doc_hash=content_hash(raw),
    )


# [region chunk]
def split_sections(body: str) -> list[tuple[str, str]]:
    """Return (heading, text) pairs. A section never crosses a heading."""
    sections, heading, lines = [], "", []
    for line in body.splitlines():
        found = re.match(r"^#{1,3}\s+(.*)", line)
        if found:
            if " ".join(lines).strip():
                sections.append((heading, " ".join(lines).strip()))
            heading, lines = found.group(1).strip(), []
        elif line.strip():
            lines.append(line.strip())
    if " ".join(lines).strip():
        sections.append((heading, " ".join(lines).strip()))
    return sections


def window(words: list[str], size: int, overlap: int) -> list[list[str]]:
    """Fixed windows of words. Each window repeats `overlap` words."""
    if not 0 <= overlap < size:
        raise ValueError("need 0 <= overlap < size")
    step = size - overlap
    out = []
    for start in range(0, max(len(words) - overlap, 1), step):
        out.append(words[start:start + size])
    return out


def chunk_document(doc: Document, size: int = 60,
                   overlap: int = 12) -> list[Chunk]:
    chunks = []
    for heading, text in split_sections(doc.body):
        path = f"{doc.title} > {heading}" if heading else doc.title
        for part in window(text.split(), size, overlap):
            n = len(chunks)
            chunks.append(Chunk(
                chunk_id=f"{doc.doc_id}#{n}", doc_id=doc.doc_id,
                title=doc.title, heading=path,
                text=f"{path}: {' '.join(part)}",
                acl=doc.acl, doc_hash=doc.doc_hash))
    return chunks
# [end chunk]


# [region sync]
@dataclass
class SyncReport:
    added: list[str]
    changed: list[str]
    removed: list[str]
    unchanged: list[str]
    failed: list[str]


class DocumentStore:
    """Holds documents and chunks. sync() only redoes what changed."""

    def __init__(self) -> None:
        self.docs: dict[str, Document] = {}
        self.chunks: dict[str, list[Chunk]] = {}

    def sync(self, folder: Path) -> SyncReport:
        report = SyncReport([], [], [], [], [])
        seen: set[str] = set()
        for path in sorted(Path(folder).glob("*.md")):
            try:
                doc = parse_document(path.read_text("utf-8"), path.stem)
            except (IngestError, yaml.YAMLError, UnicodeError) as err:
                report.failed.append(f"{path.name}: {err}")
                continue
            seen.add(doc.doc_id)
            old = self.docs.get(doc.doc_id)
            if old and old.doc_hash == doc.doc_hash:
                report.unchanged.append(doc.doc_id)
                continue
            # Delete all old chunks first, then add the new ones.
            self.docs[doc.doc_id] = doc
            self.chunks[doc.doc_id] = chunk_document(doc)
            (report.changed if old else report.added).append(doc.doc_id)
        for doc_id in sorted(set(self.docs) - seen):
            del self.docs[doc_id]
            del self.chunks[doc_id]
            report.removed.append(doc_id)
        return report

    def all_chunks(self) -> list[Chunk]:
        return [c for doc_id in sorted(self.chunks)
                for c in self.chunks[doc_id]]

    def version(self) -> str:
        """Changes whenever any document changes. Used by the cache."""
        manifest = "".join(f"{d}:{doc.doc_hash};"
                           for d, doc in sorted(self.docs.items()))
        return content_hash(manifest)[:12]
# [end sync]
