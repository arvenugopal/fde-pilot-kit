"""Document loading, chunking and a small BM25 index.

BM25 needs no model download and no GPU, so the first pilot run works on a laptop with
nothing installed. Swap in embeddings later if the eval says retrieval is the weak spot.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import yaml

STOPWORDS = frozenset(
    [
        "a",
        "about",
        "above",
        "after",
        "again",
        "against",
        "all",
        "am",
        "an",
        "and",
        "any",
        "are",
        "as",
        "at",
        "be",
        "because",
        "been",
        "before",
        "being",
        "below",
        "between",
        "both",
        "but",
        "by",
        "can",
        "could",
        "did",
        "do",
        "does",
        "doing",
        "down",
        "during",
        "each",
        "few",
        "for",
        "from",
        "further",
        "had",
        "has",
        "have",
        "having",
        "he",
        "her",
        "here",
        "hers",
        "him",
        "his",
        "how",
        "i",
        "if",
        "in",
        "into",
        "is",
        "it",
        "its",
        "itself",
        "just",
        "me",
        "more",
        "most",
        "my",
        "no",
        "nor",
        "not",
        "now",
        "of",
        "off",
        "on",
        "once",
        "only",
        "or",
        "other",
        "our",
        "ours",
        "out",
        "over",
        "own",
        "same",
        "she",
        "should",
        "so",
        "some",
        "such",
        "than",
        "that",
        "the",
        "their",
        "theirs",
        "them",
        "then",
        "there",
        "these",
        "they",
        "this",
        "those",
        "through",
        "to",
        "too",
        "under",
        "until",
        "up",
        "very",
        "was",
        "we",
        "were",
        "what",
        "when",
        "where",
        "which",
        "while",
        "who",
        "whom",
        "why",
        "will",
        "with",
        "would",
        "you",
        "your",
        "yours",
        "yourself",
        "much",
        "many",
        "may",
        "might",
        "must",
        "shall",
    ]
)

_WORD = re.compile(r"[a-z0-9£$€%]+(?:[.,][0-9]+)*")


def tokenize(text: str) -> list[str]:
    return [t for t in _WORD.findall(text.lower()) if t not in STOPWORDS]


def stem(tok: str) -> str:
    for suf in ("ing", "ies", "ly", "ed", "es", "s"):
        if len(tok) > len(suf) + 3 and tok.endswith(suf):
            tok = tok[: -len(suf)] + ("y" if suf == "ies" else "")
            break
    # "cancelling" and "cancel", "call" and "calling" end up the same
    if len(tok) > 3 and tok[-1] == tok[-2] and tok[-1] in "lptgnmdbr":
        tok = tok[:-1]
    return tok


def terms(text: str) -> list[str]:
    return [stem(t) for t in tokenize(text)]


# limit words: "maximum" rarely appears in the answer, "more than" or "up to" does
EXPANSIONS = {
    "maximum": ["more than", "up to", "at most", "no more"],
    "minimum": ["at least", "no less"],
    "deadline": ["within", "before", "by "],
    "limit": ["more than", "up to", "at most"],
}


def query_terms(text: str) -> list[str]:
    return terms(text)


def expansion_hits(question: str, sentence: str) -> list[str]:
    """Query words whose usual answer phrasing appears in the sentence."""
    q, s = tokenize(question), sentence.lower()
    return [w for w in set(q) if any(p in s for p in EXPANSIONS.get(w, []))]


def answer_units(text: str) -> list[str]:
    """Sentences, with bullet lists folded into the sentence that introduces them."""
    lines, out = text.splitlines(), []
    for line in lines:
        item = re.match(r"^\s*(?:[-*]|\d+\.)\s+(.*)$", line)
        if item and out and (out[-1].endswith(":") or out[-1].endswith(";")):
            out[-1] = out[-1] + (" " if out[-1].endswith(":") else " ") + item.group(1).strip() + ";"
        elif line.strip():
            out.append(line.strip())
    joined = "\n".join(o.rstrip(";") for o in out)
    return sentences(joined)


_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9£“‘(])|\n+")


def sentences(text: str) -> list[str]:
    out = []
    for s in _SENT.split(text):
        s = s.strip(" -*#\t")
        if len(s) > 2:
            out.append(s)
    return out


@dataclass
class Document:
    id: str
    title: str
    text: str
    source: str = ""
    meta: dict = field(default_factory=dict)


@dataclass
class Chunk:
    id: str
    doc_id: str
    title: str
    source: str
    text: str
    heading: str = ""


def _front_matter(raw: str) -> tuple[dict, str]:
    if raw.startswith("---\n"):
        end = raw.find("\n---", 4)
        if end != -1:
            meta = yaml.safe_load(raw[4:end]) or {}
            return meta, raw[end + 4 :].lstrip("\n")
    return {}, raw


_LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")


def clean_markdown(text: str) -> str:
    """Make Markdown read like prose: link text without URLs, table rows as sentences, no code fences or emphasis."""
    out = []
    in_code = False
    for line in text.splitlines():
        s = line.rstrip()
        if s.strip().startswith("```"):
            in_code = not in_code
            out.append("")
            continue
        if in_code:
            out.append(s.split("#")[0].rstrip() + ".")  # keep commands as their own short sentences
            continue
        if re.match(r"^\s*\|?\s*:?-{3,}", s):
            continue  # table separator row
        if s.strip().startswith("|") and s.strip().endswith("|"):
            cells = [c.strip() for c in s.strip().strip("|").split("|")]
            cells = [c for c in cells if c]
            s = ": ".join(cells[:1]) + (" - " + "; ".join(cells[1:]) if len(cells) > 1 else "")
            s = s.rstrip(".") + "."
        s = _LINK.sub(r"\1", s)
        s = s.replace("**", "").replace("`", "")
        # join hard-wrapped lines back into one paragraph line
        starts_block = re.match(r"^\s*([-*+]\s|\d+[.)]\s|#|\|)", s) is not None
        if (
            out
            and s.strip()
            and out[-1].strip()
            and not starts_block
            and not out[-1].lstrip().startswith(("#", "|"))
            and not out[-1].rstrip().endswith((".", ":", "?", "!"))
            and not re.match(r"^\s*[-*+]\s", out[-1])
        ):
            out[-1] = out[-1].rstrip() + " " + s.strip()
        else:
            out.append(s)
    return "\n".join(out)


def load_documents(folder: Path) -> list[Document]:
    docs = []
    for f in sorted(folder.rglob("*")):
        if f.suffix.lower() not in {".md", ".txt"} or not f.is_file() or f.name.lower() == "readme.md":
            continue
        meta, body = _front_matter(f.read_text(encoding="utf-8"))
        title = meta.get("title")
        if not title:
            m = re.search(r"^#\s+(.+)$", body, re.M)
            title = m.group(1).strip() if m else f.stem
        docs.append(
            Document(
                id=f.stem,
                title=str(title),
                text=clean_markdown(body),
                source=str(meta.get("source", f.name)),
                meta=meta,
            )
        )
    return docs


def chunk_document(doc: Document, size: int = 900, overlap: int = 150) -> list[Chunk]:
    """Split on headings first, then pack paragraphs up to `size` characters."""
    sections: list[tuple[str, str]] = []
    heading = ""
    buf: list[str] = []
    for line in doc.text.splitlines():
        m = re.match(r"^#{1,6}\s+(.*)$", line)
        if m:
            if "".join(buf).strip():
                sections.append((heading, "\n".join(buf).strip()))
            heading, buf = m.group(1).strip(), []
        else:
            buf.append(line)
    if "".join(buf).strip():
        sections.append((heading, "\n".join(buf).strip()))

    chunks: list[Chunk] = []
    for heading, body in sections:
        paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
        cur = ""
        for para in paras:
            while len(para) > size:
                cut = para.rfind(" ", 0, size)
                cut = cut if cut > size // 2 else size
                piece, para = para[:cut], para[cut - overlap if cut > overlap else cut :].lstrip()
                if cur:
                    chunks.append(_mk(doc, len(chunks), heading, cur))
                    cur = ""
                chunks.append(_mk(doc, len(chunks), heading, piece))
            if len(cur) + len(para) + 2 > size and cur:
                chunks.append(_mk(doc, len(chunks), heading, cur))
                tail = cur[-overlap:] if overlap else ""
                cur = (tail[tail.find(" ") + 1 :] + "\n\n" if " " in tail else "") + para
            else:
                cur = f"{cur}\n\n{para}" if cur else para
        if cur:
            chunks.append(_mk(doc, len(chunks), heading, cur))
    return chunks


def _mk(doc: Document, i: int, heading: str, text: str) -> Chunk:
    return Chunk(
        id=f"{doc.id}#{i}",
        doc_id=doc.id,
        title=doc.title,
        source=doc.source,
        text=text.strip(),
        heading=heading,
    )


class BM25:
    def __init__(self, chunks: list[Chunk], k1: float = 1.4, b: float = 0.75):
        self.chunks = chunks
        self.k1, self.b = k1, b
        # title and heading words count too: "what is the SSP rate" should find the SSP page
        self.tf = [Counter(terms(f"{c.title} {c.heading} {c.text}")) for c in chunks]
        self.fields = [set(terms(f"{c.title} {c.heading}")) for c in chunks]
        self.len = [sum(t.values()) for t in self.tf]
        self.avg = (sum(self.len) / len(self.len)) if self.len else 0.0
        df: Counter = Counter()
        for t in self.tf:
            df.update(t.keys())
        n = len(chunks)
        self.idf = {w: math.log(1 + (n - d + 0.5) / (d + 0.5)) for w, d in df.items()}

    def search(self, query: str, k: int = 4) -> list[tuple[Chunk, float]]:
        q = terms(query)
        scores = []
        for i, tf in enumerate(self.tf):
            s = 0.0
            for w in q:
                f = tf.get(w)
                if not f:
                    continue
                s += (
                    self.idf[w]
                    * f
                    * (self.k1 + 1)
                    / (f + self.k1 * (1 - self.b + self.b * self.len[i] / (self.avg or 1)))
                )
            # a query word in the title or section heading is a strong topical signal
            s += sum(0.6 * self.idf.get(w, 0.0) for w in set(q) if w in self.fields[i])
            if s > 0:
                scores.append((self.chunks[i], s))
        scores.sort(key=lambda x: -x[1])
        return scores[:k]


def overlap_score(query: str, sentence: str, idf: dict[str, float] | None = None) -> float:
    q = set(terms(query))
    s = set(terms(sentence))
    if not q or not s:
        return 0.0
    hit = q & s
    weight = sum((idf or {}).get(w, 1.0) for w in hit)
    has_number = 0.3 if re.search(r"\d", sentence) else 0.0
    return weight / (1 + 0.02 * len(s)) + (has_number if hit else 0.0)
