#!/usr/bin/env python3
"""Turn the chapters into a MkDocs site (GitHub Pages).

    python3 handbook/build/site.py          # writes handbook/site_docs/ and handbook/mkdocs.yml
    mkdocs build -f handbook/mkdocs.yml     # writes handbook/out/site/

The chapters are written in Pandoc Markdown for the PDF build. This script
changes the few Pandoc parts that MkDocs does not know: boxes (fenced divs),
code includes, diagram captions and "Chapter N" references.
"""

import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # handbook/
CH = ROOT / "chapters"
DOCS = ROOT / "site_docs"
BOOK = json.loads((ROOT / "build" / "book.json").read_text())
REPO = "https://github.com/arvenugopal/fde-pilot-kit"
ORIGINAL = "https://github.com/lilyanAhmetoglu/fde-interview-handbook"

# box class -> (MkDocs Material admonition type, label, collapsed)
BOX = {
    "key": ("tip", "Key idea", False),
    "say": ("quote", "Say it in the interview", False),
    "mistake": ("failure", "Common mistake", False),
    "example": ("example", "Example", False),
    "warn": ("warning", "Be careful", False),
    "check": ("question", "Check yourself", False),
    "answer": ("success", "Answer", True),
    "strong": ("success", "Strong answer", False),
    "weak": ("danger", "Weak answer", False),
    "script": ("note", "Script", False),
    "reported": ("info", "Reported question", False),
    "practice": ("question", "Practice question", False),
    "added": ("abstract", "Added in this edition", False),
}


def chapter_files():
    files = {}
    for part in BOOK["parts"]:
        for cid in part["chapters"]:
            f = sorted(CH.glob(f"{cid}-*.md"))[0]
            files[cid] = f
    return files


FILES = chapter_files()
ORDER = [c for p in BOOK["parts"] for c in p["chapters"]]


def title_of(cid):
    return FILES[cid].read_text("utf-8").split("\n", 1)[0].lstrip("# ").strip()


# ---------- includes ----------
INC = re.compile(r"^```\{\.(\w+)\s+([^}]*)\}\s*\n(?:.*?\n)??```\s*$", re.M | re.S)


def attr(s, k):
    m = re.search(k + r'=(?:"([^"]*)"|(\S+))', s)
    return (m.group(1) if m.group(1) is not None else m.group(2)) if m else None


def dedent(t):
    lines = t.split("\n")
    ind = [len(x) - len(x.lstrip()) for x in lines if x.strip()]
    n = min(ind) if ind else 0
    return "\n".join(x[n:] for x in lines)


def includes(md):
    def rep(m):
        lang, a = m.group(1), m.group(2)
        f = attr(a, "include")
        if not f:
            return f"```{lang}"  # a plain block with attributes
        t = (ROOT / f).read_text("utf-8")
        r = attr(a, "region")
        if r:
            mm = re.search(
                rf"^[ \t]*(?:#|//|--) \[region {re.escape(r)}\][^\n]*\n(.*?)^[ \t]*(?:#|//|--) \[end {re.escape(r)}\]",
                t, re.S | re.M)
            t = mm.group(1) if mm else f"MISSING REGION {r}"
        t = re.sub(r"^[ \t]*(?:#|//|--) \[(?:region|end) [^\n]*\n", "", t, flags=re.M)
        t = dedent(t).strip("\n")
        name = attr(a, "caption")
        name = name if name is not None else (Path(f).name if lang != "text" else "")
        head = f'```{lang} title="{name}"' if name else f"```{lang}"
        return f"{head}\n{t}\n```"

    return INC.sub(rep, md)


# ---------- diagrams ----------
def diagrams(md):
    def rep(m):
        cap = attr(m.group(1) or "", "caption") or ""
        out = f"```mermaid\n{m.group(2).rstrip()}\n```\n"
        return out + (f"\n*{cap}*\n" if cap else "")

    return re.sub(r"^```mermaid(?:\s*\{([^}]*)\})?\s*\n(.*?)^```\s*$", rep, md, flags=re.S | re.M)


# ---------- boxes ----------
def boxes(md):
    lines, out, stack = md.split("\n"), [], []
    fence = False
    for line in lines:
        if line.startswith("```"):
            fence = not fence
        if not fence and re.match(r"^:::+\s*$", line) and stack:
            stack.pop()
            out.append("")
            continue
        m = None if fence else re.match(r"^:::+\s*(?:\{([^}]*)\}|(\w+))\s*$", line)
        if m:
            spec = m.group(1) or "." + m.group(2)
            cls = re.findall(r"\.([\w-]+)", spec)
            title = attr(spec, "title")
            known = next((c for c in cls if c in BOX), None)
            indent = "    " * len(stack)
            if known:
                kind, label, closed = BOX[known]
                text = f"{label}: {title}" if title else label
                out.append(f'{indent}{"???" if closed else "!!!"} {kind} "{text}"')
                out.append("")
                stack.append(1)
            else:
                stack.append(0)  # layout-only wrapper: keep the content, drop the box
            continue
        depth = sum(stack)
        out.append(("    " * depth + line) if line.strip() and depth else line)
    return "\n".join(out)


# ---------- "Chapter 7" -> link ----------
def chapter_links(md):
    def num_to_id(n):
        return n.zfill(2) if n.isdigit() else n

    def link(n):
        cid = num_to_id(n)
        if cid not in FILES:
            return n
        return f"[{title_of(cid)}]({FILES[cid].stem}.md)"

    segs = re.split(r"(^```.*?^```\s*$)", md, flags=re.S | re.M)
    for i, s in enumerate(segs):
        if s.startswith("```"):
            continue
        s = re.sub(r"\bChapter (\d{1,2}b?)\b(?!\.\d)", lambda m: "the chapter " + link(m.group(1)), s)
        s = re.sub(
            r"\bChapters ((?:\d{1,2}b?)(?:(?:,\s*|\s+and\s+|\s+or\s+|\s+to\s+)\d{1,2}b?)+)",
            lambda m: "the chapters " + re.sub(r"\d{1,2}b?", lambda x: link(x.group(0)), m.group(1)), s)
        segs[i] = s
    return "".join(segs)


def credit_line(cid):
    if cid[0].isdigit() and len(cid) == 2 and cid != "00" or cid in ("19b", "A", "B"):
        return (f"\n\n---\n\n*This chapter is from [The Forward Deployed Engineer Interview Handbook]({ORIGINAL}) "
                "(843 pages) by Lilyan Aldimashki, CC BY-NC-SA 4.0. In this enhanced edition, only the "
                "\"Start here\" box was added.*\n")
    return ("\n\n---\n\n*New in the enhanced community edition by Venugopal A.R., which builds on "
            f"[The Forward Deployed Engineer Interview Handbook]({ORIGINAL}) by Lilyan Aldimashki. "
            "Text CC BY-NC-SA 4.0, code MIT.*\n")


def convert(cid):
    md = FILES[cid].read_text("utf-8")
    md = includes(md)
    md = diagrams(md)
    md = boxes(md)
    md = chapter_links(md)
    md = re.sub(r"^## Sources\s*$", "## Sources", md, flags=re.M)
    return md + credit_line(cid)


def index_page():
    rows = []
    for i, p in enumerate(BOOK["parts"], 1):
        names = ", ".join(f"[{title_of(c)}]({FILES[c].stem}.md)" for c in p["chapters"])
        rows.append(f"| {i} | **{p['title']}** | {names} |")
    new = sum(1 for c in ORDER if c in ("00", "00b") or re.fullmatch(r"\d\d[a-h]", c))
    return f"""# The Forward Deployed Engineer Handbook: Enhanced Community Edition

From the basics to the final round, with four clouds, DevOps, LLMOps and production AI labs.

!!! abstract "Credits"
    This edition builds on **[The Forward Deployed Engineer Interview Handbook]({ORIGINAL})** (843 pages)
    by **Lilyan Aldimashki** (GitHub user `lilyanAhmetoglu`). Her 32 chapters are kept, each with a new
    "Start here" box. {new} new chapters with hands-on labs were added.

    **Enhanced and polished for the community by Venugopal A.R.** Lilyan Aldimashki does not endorse
    this edition.

## Start in three steps

1. Read [How to use this enhanced edition](00-start-here.md) and pick a study path.
2. Set up your laptop with [Set up your laptop for the labs](00b-lab-setup.md).
3. Run your first lab:

```bash
git clone {REPO}
cd fde-pilot-kit
python3 -m venv .venv && source .venv/bin/activate
pip install -r handbook/requirements.txt
LAB=solution python3 -m pytest handbook/labs/00-start-here
```

Every lab runs on your laptop for free. Models are fake or local (Ollama). Cloud labs stop at
`terraform test` with mocked providers, so no cloud account is needed and nothing is billed.

## The nine parts

| Part | Title | Chapters |
|---|---|---|
{chr(10).join(rows)}

## Licence

- **Text, figures and cover:** [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
  Share it and build on it. Name the source, do not sell it, and use the same licence.
- **Code** in `handbook/code/` and `handbook/labs/`: MIT.

## Accuracy

The original author notes that her text was written with an AI model and checked by a second one,
that customers and numbers in the cases are invented, and that the examples use fake models.
Facts in the new chapters were checked on 24 December 2026 against the sources listed at the end of
each chapter. Check prices, laws, service names and interview steps again before you use them.
Company and product names belong to their owners.
"""


def mkdocs_yml():
    nav = ["  - Home: index.md"]
    for i, p in enumerate(BOOK["parts"], 1):
        label = p["title"] if p["title"] == "Appendices" else f"{i}. {p['title']}"
        nav.append(f'  - "{label}":')
        for c in p["chapters"]:
            t = title_of(c).replace('"', "'")
            nav.append(f'      - "{t}": {FILES[c].stem}.md')
    return f"""site_name: "FDE Handbook: Enhanced Community Edition"
site_description: "Forward deployed engineering from the basics to production, on AWS, GCP, Azure and Oracle"
site_author: "Venugopal A.R., building on the original by Lilyan Aldimashki"
repo_url: {REPO}
copyright: "Original book by Lilyan Aldimashki. Enhanced edition by Venugopal A.R. Text CC BY-NC-SA 4.0, code MIT."
docs_dir: site_docs
site_dir: out/site
theme:
  name: material
  features: [navigation.sections, navigation.footer, navigation.top, search.highlight, content.code.copy, toc.follow]
  palette:
    - scheme: default
      primary: teal
      toggle: {{icon: material/weather-night, name: Dark mode}}
    - scheme: slate
      primary: teal
      toggle: {{icon: material/weather-sunny, name: Light mode}}
markdown_extensions:
  - admonition
  - attr_list
  - tables
  - toc: {{permalink: true}}
  - pymdownx.details
  - pymdownx.highlight
  - pymdownx.inlinehilite
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
          format: !!python/name:pymdownx.superfences.fence_code_format
nav:
{chr(10).join(nav)}
"""


def main():
    if DOCS.exists():
        shutil.rmtree(DOCS)
    DOCS.mkdir()
    for cid in ORDER:
        (DOCS / f"{FILES[cid].stem}.md").write_text(convert(cid), "utf-8")
    (DOCS / "index.md").write_text(index_page(), "utf-8")
    (ROOT / "mkdocs.yml").write_text(mkdocs_yml(), "utf-8")
    print(f"wrote {len(ORDER) + 1} pages to {DOCS.relative_to(ROOT.parent)}")


if __name__ == "__main__":
    main()
