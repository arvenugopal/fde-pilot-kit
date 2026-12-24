#!/usr/bin/env python3
"""Build the handbook (or one chapter) from Markdown to PDF.

Original build script by Lilyan Aldimashki (MIT). Changed for the enhanced
community edition: new box type "added", edition title and file name.

  python3 build/build.py --chapter 07      -> out/ch07.pdf + report
  python3 build/build.py --all             -> out/handbook.pdf
"""
import argparse, hashlib, html, json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CH = ROOT / "chapters"; OUT = ROOT / "out"; MMD = ROOT / "build" / "mmd"
MMD.mkdir(exist_ok=True, parents=True); OUT.mkdir(exist_ok=True)
MAXCODE = 78
problems = []
def problem(ch, msg): problems.append(f"[{ch}] {msg}")

# ---------- code includes ----------
INC = re.compile(r"^```\{\.(\w+)\s+([^}]*)\}\s*\n(?:.*?\n)??```\s*$", re.M | re.S)
def attr(s, k):
    m = re.search(k + r'=(?:"([^"]*)"|(\S+))', s); return (m.group(1) if m.group(1) is not None else m.group(2)) if m else None
def dedent(t):
    ls = t.split("\n"); ind = [len(l) - len(l.lstrip()) for l in ls if l.strip()]
    n = min(ind) if ind else 0; return "\n".join(l[n:] for l in ls)
def do_includes(ch, md):
    def rep(m):
        lang, a = m.group(1), m.group(2); f = attr(a, "include")
        if not f: return m.group(0)
        p = ROOT / f
        if not p.exists(): problem(ch, f"include file missing: {f}"); return f"```\nMISSING {f}\n```"
        t = p.read_text(); r = attr(a, "region")
        if r:
            mm = re.search(rf"^[ \t]*(?:#|//|--) \[region {re.escape(r)}\][^\n]*\n(.*?)^[ \t]*(?:#|//|--) \[end {re.escape(r)}\]", t, re.S | re.M)
            if not mm: problem(ch, f"region {r} missing in {f}"); return f"```\nMISSING REGION {r}\n```"
            t = mm.group(1)
        t = re.sub(r"^[ \t]*(?:#|//|--) \[(?:region|end) [^\n]*\n", "", t, flags=re.M)
        t = dedent(t).strip("\n")
        cap = attr(a, "caption"); name = cap if cap is not None else (Path(f).name if lang != "text" else "")
        head = f'<div class="codefile">{html.escape(name)}</div>\n\n' if name else ""
        return f"{head}```{lang}\n{t}\n```"
    return INC.sub(rep, md)

# ---------- mermaid ----------
def render_mermaid(jobs):
    todo = [(h, s) for h, s in jobs if not (MMD / f"{h}.png").exists()]
    if not todo: return {}
    if not (ROOT / "build/node/node_modules/mermaid/dist/mermaid.min.js").exists():
        return {h: "diagram not rendered (no Mermaid here); new chapters must not use mermaid" for h, _ in todo}
    from playwright.sync_api import sync_playwright
    errs = {}
    js = (ROOT / "build/node/node_modules/mermaid/dist/mermaid.min.js").read_text()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(device_scale_factor=3, viewport={"width": 1100, "height": 1400})
        pg.set_content("<html><body style='margin:0;background:#fff'><div id=o style='display:inline-block;padding:4px'></div></body></html>")
        pg.add_script_tag(content=js)
        pg.evaluate("""()=>mermaid.initialize({startOnLoad:false,theme:'base',securityLevel:'loose',
          fontFamily:"'Source Sans 3'",
          themeVariables:{fontSize:'15px',primaryColor:'#e8f1f3',primaryTextColor:'#17222b',primaryBorderColor:'#0f5e6e',
          lineColor:'#51606b',secondaryColor:'#fbf0dc',tertiaryColor:'#f5f7f8',clusterBkg:'#f5f7f8',clusterBorder:'#c5ced4',
          noteBkgColor:'#fbf0dc',noteBorderColor:'#c98a1b',actorBkg:'#e8f1f3',actorBorder:'#0f5e6e',edgeLabelBackground:'#ffffff'},
          flowchart:{curve:'basis',useMaxWidth:false,nodeSpacing:34,rankSpacing:38,padding:10},sequence:{useMaxWidth:false,mirrorActors:false}})""")
        for h, s in todo:
            try:
                pg.evaluate("""async([h,s])=>{const o=document.getElementById('o');o.innerHTML='';
                   const r=await mermaid.render('m'+h,s);o.innerHTML=r.svg;}""", [h, s])
                pg.locator("#o").screenshot(path=str(MMD / f"{h}.png"))
            except Exception as e:
                errs[h] = str(e).split("\n")[0][:200]
        b.close()
    return errs
MER = re.compile(r"^```mermaid(?:\s*\{([^}]*)\})?\s*\n(.*?)^```\s*$", re.S | re.M)
def do_mermaid(ch, md):
    jobs = []
    def rep(m):
        src = m.group(2).strip(); h = hashlib.sha1(("v3" + src).encode()).hexdigest()[:14]
        jobs.append((h, src)); cap = attr(m.group(1) or "", "caption") or ""
        if not cap: problem(ch, "mermaid diagram without caption: " + src[:50].replace("\n", " "))
        return f'\n<figure class="dia"><img src="MMD:{h}"><figcaption>{html.escape(cap)}</figcaption></figure>\n'
    md = MER.sub(rep, md)
    errs = render_mermaid(jobs)
    for h, e in errs.items(): problem(ch, f"mermaid error {h}: {e}")
    from PIL import Image
    def size(m):
        p = MMD / f"{m.group(1)}.png"
        if not p.exists(): return 'src=""'
        w, hh = Image.open(p).size
        # 3x pixels -> css px; page text width is about 537 css px, height limit 560
        sc = min(1.0, 552 / (w / 3), 560 / (hh / 3))
        if sc < 0.62: problem(ch, f"diagram {m.group(1)} is shrunk to {sc:.0%}; text will be small. Make it narrower or shorter.")
        return f'src="{p}" style="width:{w/3*sc:.0f}px"'
    return re.sub(r'src="MMD:(\w+)"', size, md)

# ---------- sources ----------
def do_sources(ch, md):
    parts = re.split(r"^## Sources\s*$", md, maxsplit=1, flags=re.M)
    body = parts[0]; src = parts[1] if len(parts) > 1 else ""
    ids = set(re.findall(r"^S(\d+)\.", src, re.M)); used = set(re.findall(r"\bS(\d+)(?=[\],])", body))
    for u in sorted(used - ids, key=int): problem(ch, f"[S{u}] used in text but not in Sources")
    for u in sorted(ids - used, key=int): problem(ch, f"S{u} listed in Sources but never used")
    def cite(m):
        return "<sup class='cite'>" + ", ".join(f'<a href="#ch{ch}-S{n}">{n}</a>' for n in re.findall(r"S(\d+)", m.group(0))) + "</sup>"
    segs = re.split(r"(^```.*?^```\s*$)", body, flags=re.S | re.M)
    body = "".join(s if s.startswith("```") else re.sub(r"\s?\[S\d+(?:,\s*S\d+)*\]", cite, s) for s in segs)
    if src:
        items = re.findall(r"^S(\d+)\.\s*(.*?)(?=^S\d+\.|\Z)", src, re.S | re.M)
        li = "".join(f'<div class="src" id="ch{ch}-S{n}"><b>{n}</b> ' + re.sub(r"<?(https?://[^\s>]+[^\s>.,)])>?", lambda m: f'<a href="{html.escape(m.group(1))}">{html.escape(m.group(1))}</a>', t.strip()) + "</div>\n" for n, t in items)
        body += f'\n\n## Sources {{.sources}}\n\n<div class="srcs">\n{li}</div>\n'
    return body

# ---------- chapter ----------
LABEL = {"key": "Key idea", "say": "Say it in the interview", "mistake": "Common mistake", "example": "Example",
         "warn": "Be careful", "check": "Check yourself", "answer": "Answer", "strong": "Strong answer", "weak": "Weak answer", "script": "Script", "reported": "Reported question", "practice": "Practice question", "added": "Added in this edition"}
def plain(md):
    t = re.sub(r"^```.*?^```\s*$", "", md, flags=re.S | re.M); t = t.split("\n## Sources")[0]
    t = re.sub(r"^\|.*$", "", t, flags=re.M); t = re.sub(r"^:::.*$", "", t, flags=re.M); t = re.sub(r"^#+ .*$", "", t, flags=re.M)
    t = re.sub(r"\[S\d+(?:, ?S\d+)*\]", "", t); t = re.sub(r"[*_`]", "", t); return t
def report(ch, md, raw):
    t = plain(md); words = len(re.findall(r"\b\w[\w'-]*", t))
    sents = [s.strip() for p in re.split(r"\n\s*\n|\n[-*\d]", t) for s in re.split(r"(?<=[.!?])\s+", p.replace("\n", " ")) if s.strip()]
    n = [len(s.split()) for s in sents]; longs = [s for s in sents if len(s.split()) > 24]
    print(f"ch{ch}: words(prose)={words} sentences={len(n)} avg_len={sum(n)/max(1,len(n)):.1f} long(>24)={len(longs)}")
    for s in longs[:12]: print("   LONG:", s[:170])
    for m in re.finditer(r"^```(\w*)\n(.*?)^```", raw, re.S | re.M):
        if m.group(1) in ("python", "typescript", "sql", "ts", "py") and m.group(2).count("\n") > 9:
            problem(ch, "inline code block longer than 9 lines; move it to code/ and include it: " + m.group(2)[:50].replace("\n", " / "))
    for m in re.finditer(r"^```[^\n]*\n(.*?)^```", md, re.S | re.M):
        for l in m.group(1).split("\n"):
            if len(l) > MAXCODE: problem(ch, f"code line has {len(l)} chars (max {MAXCODE}): {l.strip()[:60]}")
    if "—" in t: problem(ch, f"{t.count('—')} em dashes in prose; use a full stop, comma or colon")
def chapter_html(ch, quiet=False):
    f = sorted(CH.glob(f"{ch}-*.md")); 
    if not f: sys.exit(f"no chapter {ch}")
    raw = f[0].read_text(); md = do_includes(ch, raw)
    if not quiet: report(ch, md, raw)
    md = do_mermaid(ch, md); md = do_sources(ch, md)
    r = subprocess.run(["pandoc", "-f", "markdown-implicit_figures-smart+pipe_tables+fenced_divs+backtick_code_blocks-tex_math_dollars-yaml_metadata_block-citations+raw_html", "-t", "html5", f"--id-prefix=ch{ch}-", "--wrap=none"], input=md, text=True, capture_output=True)
    if r.returncode: sys.exit(r.stderr)
    h = r.stdout
    if r.stderr.strip(): problem(ch, "pandoc: " + r.stderr.strip()[:300])
    if re.search(r">\s*:::|^:::", h, re.M): problem(ch, "unclosed or wrong ::: box")
    for c, lab in LABEL.items():
        def add(m, c=c, lab=lab):
            t = re.search(r'(?:data-)?title="([^"]*)"', m.group(0)); extra = f": {t.group(1)}" if t else ""
            return f'<div class="box {c}"><div class="lab">{lab}{extra}</div>'
        h = re.sub(rf'<div class="{c}"[^>]*>', add, h)
    h = re.sub(r"<table[^>]*>", "<table>", h); h = re.sub(r"<colgroup>.*?</colgroup>", "", h, flags=re.S)
    h = re.sub(r"<h1[^>]*>(.*?)</h1>", lambda m: f'<div class="chno">Chapter {disp(ch)}</div><h1 id="ch{ch}">{m.group(1)}</h1>' if ch[0].isdigit() else f'<div class="chno">Appendix {ch}</div><h1 id="ch{ch}">{m.group(1)}</h1>', h, count=1, flags=re.S)
    h = renumber(h)
    title = re.sub("<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S).group(1))
    return title, f'<section class="chapter">{h}</section>', re.findall(r'<h2[^>]*id="([^"]+)"[^>]*>(.*?)</h2>', h, re.S)

def disp(ch):
    """Displayed chapter number for a chapter id, from the order in book.json."""
    order = [c for p in json.loads((ROOT / "build/book.json").read_text())["parts"] for c in p["chapters"]]
    nums = [c for c in order if c[0].isdigit()]
    return str(nums.index(ch) + 1) if ch in nums else ch
def renumber(h):
    """Rewrite 'Chapter 20' (an id) to the displayed number, also in lists such as 'Chapters 15, 16 and 20b'."""
    def one(m):
        def sub(x):
            i = x.group(0).zfill(2) if x.group(0).isdigit() else x.group(0); d = disp(i)
            return f'<a href="#ch{i}">{d}</a>'
        return m.group(1) + re.sub(r"\d{1,2}b?", sub, m.group(2))
    def table(m):
        t = m.group(0); ths = [re.sub("<[^>]+>", "", x).strip().lower() for x in re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)]
        idx = {i for i, x in enumerate(ths) if re.fullmatch(r"(see |book |read )?chapters?( in this book)?", x)}
        if not idx: return t
        def row(r):
            k = [-1]
            def cell(c):
                k[0] += 1
                return c.group(1) + "Chapter§" + c.group(2) + c.group(3) if k[0] in idx and re.fullmatch(r"\s*\d{1,2}b?(?:\s*(?:,|and|or|to)\s*\d{1,2}b?)*\s*", c.group(2)) else c.group(0)
            return re.sub(r"(<td[^>]*>)(.*?)(</td>)", cell, r.group(0), flags=re.S)
        t = re.sub(r"<tr[^>]*>.*?</tr>", row, t, flags=re.S)
        return re.sub(r"Chapter§([^<]*)", lambda m2: one(re.match(r"()(.*)", m2.group(1), re.S)), t)
    h = re.sub(r"<table>.*?</table>", table, h, flags=re.S)
    segs = re.split(r"(<a [^>]*>.*?</a>|<pre.*?</pre>|<h1.*?</h1>|<div class=\"chno\">.*?</div>|<div class=\"srcs\">.*)", h, flags=re.S)
    return "".join(s if s.startswith(("<a ", "<pre", "<h1", '<div class="srcs', '<div class="chno')) else re.sub(r"(Chapters\s+)(\d{1,2}b?(?:(?:,\s*(?:and\s+)?|\s+(?:and|or|to)\s+)\d{1,2}b?)*)(?!\d|\.\d)|(Chapter\s+)(\d{1,2}b?)(?!\d|\.\d)", lambda m: one(m) if m.group(1) else one(re.match(r"(Chapter\s+)(.*)", m.group(0), re.S)), s) for s in segs)

def pdf(body, out):
    from weasyprint import HTML
    import logging; logging.getLogger("weasyprint").setLevel(logging.ERROR)
    css = (ROOT / "build/book.css").read_text()
    doc = f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>The Forward Deployed Engineer Handbook: Enhanced Community Edition</title><meta name='author' content='Lilyan Aldimashki (original); enhanced edition by Venugopal A.R.'><style>{css}</style></head><body>{body}</body></html>"
    (OUT / (Path(out).stem + ".html")).write_text(doc)
    d = HTML(string=doc, base_url=str(ROOT)).render(); d.write_pdf(out); return len(d.pages)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--chapter"); ap.add_argument("--all", action="store_true"); ap.add_argument("--nopdf", action="store_true"); a = ap.parse_args()
    if a.chapter:
        t, h, _ = chapter_html(a.chapter)
        if not a.nopdf: print("pages:", pdf(h, str(OUT / f"ch{a.chapter}.pdf")), "->", f"out/ch{a.chapter}.pdf")
    if a.all:
        book = json.loads((ROOT / "build/book.json").read_text()); front = (ROOT / "build/front.html").read_text(); body = ""; toc = ""
        for i, part in enumerate(book["parts"]):
            chs = []; toc += f'<div class="tpart">{html.escape(part["title"])}</div>'
            for ch in part["chapters"]:
                t, h, h2 = chapter_html(ch); num = disp(ch)
                toc += f'<div class="tch"><a href="#ch{ch}"><span class="n">{num}</span>{t}</a></div>'
                toc += "".join(f'<div class="ts"><a href="#{i2}">{re.sub("<[^>]+>","",x)}</a></div>' for i2, x in h2 if "sources" not in i2.lower().split("-")[1:2] and re.sub("<[^>]+>","",x).strip() not in ("Check yourself","Remember"))
                chs.append(h)
            lst = "".join(f"<li>{re.search(r'<h1[^>]*>(.*?)</h1>', c, re.S).group(1)}</li>" for c in chs)
            body += f'<section class="part"><div class="pn">Part {i+1}</div><div class="pt">{html.escape(part["title"])}</div><p>{html.escape(part["intro"])}</p><ul>{lst}</ul></section>' + "".join(chs)
        full = front + f'<section class="toc"><h1 class="toch">Contents</h1>{toc}</section>' + body + (ROOT / "build/back.html").read_text()
        print("pages:", pdf(full, str(OUT / "fde-handbook-enhanced-edition.pdf")))
    if problems:
        print(f"\n{len(problems)} PROBLEMS"); [print(" -", x) for x in problems]
    else: print("no problems found")
main()
