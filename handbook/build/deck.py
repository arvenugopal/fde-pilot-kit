#!/usr/bin/env python3
"""Make the short overview deck for presenting the enhanced edition.

    pip install python-pptx
    python3 handbook/build/deck.py      # writes handbook/deck/fde-handbook-overview.pptx
"""

import json
import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Pt

ROOT = Path(__file__).resolve().parent.parent
BOOK = json.loads((ROOT / "build" / "book.json").read_text())
OUT = ROOT / "deck" / "fde-handbook-overview.pptx"

TEAL = RGBColor(0x0F, 0x5E, 0x6E)
DARK = RGBColor(0x17, 0x22, 0x2B)
CREAM = RGBColor(0xFD, 0xF3, 0xE1)
GREY = RGBColor(0x51, 0x60, 0x6B)
LIGHT = RGBColor(0xE8, 0xF1, 0xF3)
AMBER = RGBColor(0xC9, 0x8A, 0x1B)

W, H = Emu(12192000), Emu(6858000)  # 16:9


def counts():
    labs = [p for p in (ROOT / "labs").iterdir() if p.is_dir() and not p.name.startswith("_")]
    import os
    import subprocess
    import sys
    run = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", str(ROOT / "labs")],
                         capture_output=True, text=True, env={**os.environ, "LAB": "solution"})
    tests = sum(int(n) for n in re.findall(r"^\S+\.py: (\d+)$", run.stdout, re.M))
    chapters = sum(len(p["chapters"]) for p in BOOK["parts"])
    tf = len(list((ROOT / "labs").rglob("*.tftest.hcl")))
    return chapters, len(labs), tests, tf


def text(slide, x, y, w, h, lines, size=18, color=DARK, bold_first=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.color.rgb = color
        run.font.bold = bold_first and i == 0
        p.space_after = Pt(6)
    return box


def band(slide, color=TEAL):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Emu(1000000))
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    return s


def title_slide(prs, title, lines):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    band(s)
    text(s, 500000, 230000, 11200000, 700000, [title], size=30, color=RGBColor(255, 255, 255), bold_first=True)
    text(s, 600000, 1350000, 11000000, 5200000, lines, size=22)
    return s


def card(slide, x, y, w, h, head, body, fill=LIGHT):
    r = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(x), Emu(y), Emu(w), Emu(h))
    r.fill.solid()
    r.fill.fore_color.rgb = fill
    r.line.color.rgb = TEAL
    r.adjustments[0] = 0.08
    text(slide, x + 120000, y + 80000, w - 240000, 450000, [head], size=16, color=TEAL, bold_first=True)
    text(slide, x + 120000, y + 520000, w - 240000, h - 560000, body, size=14, color=DARK)


def main():
    chapters, labs, tests, tf = counts()
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H

    # 1 cover
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.shapes.add_picture(str(ROOT / "build" / "art" / "front.jpg"), Emu(7600000), 0, height=H)
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Emu(7600000), H)
    r.fill.solid()
    r.fill.fore_color.rgb = RGBColor(0x0F, 0x45, 0x52)
    r.line.fill.background()
    text(s, 500000, 900000, 6800000, 2200000, ["The Forward Deployed Engineer Handbook"], size=40,
         color=CREAM, bold_first=True)
    text(s, 500000, 3100000, 6800000, 1200000,
         ["Enhanced community edition: from the basics to production, on AWS, GCP, Azure and Oracle"],
         size=18, color=RGBColor(255, 255, 255))
    text(s, 500000, 4700000, 6800000, 1500000,
         ["Enhanced and polished for the community by Venugopal A.R.",
          "Builds on the 843-page original by Lilyan Aldimashki (GitHub: lilyanAhmetoglu)"],
         size=14, color=RGBColor(0xD8, 0xE6, 0xE9))
    del bg

    # 2 why
    title_slide(prs, "Why this edition", [
        "The original handbook is a strong interview guide: 843 pages, 268 questions, solved rounds.",
        "It teaches the ideas with small code examples on fake models.",
        "Engineers also need to do the work: deploy on a real cloud, run it in production, pass a bank's review.",
        "This edition keeps every original chapter and adds the hands-on path from laptop to production.",
    ])

    # 3 numbers
    s = prs.slides.add_slide(prs.slide_layouts[6])
    band(s)
    text(s, 500000, 230000, 11200000, 700000, ["What is in it"], size=30, color=RGBColor(255, 255, 255),
         bold_first=True)
    stats = [(f"{chapters}", "chapters in 9 parts"), ("24", "new chapters"), (f"{labs}", "hands-on labs"),
             (f"{tests}", "automatic lab checks"), ("4", "clouds, same structure"), ("4", "production AI tracks")]
    for i, (n, label) in enumerate(stats):
        x = 600000 + (i % 3) * 3700000
        y = 1500000 + (i // 3) * 2400000
        text(s, x, y, 3400000, 1000000, [n], size=54, color=TEAL, bold_first=True, align=PP_ALIGN.CENTER)
        text(s, x, y + 1100000, 3400000, 600000, [label], size=18, color=GREY, align=PP_ALIGN.CENTER)

    # 4 the nine parts
    s = prs.slides.add_slide(prs.slide_layouts[6])
    band(s)
    text(s, 500000, 230000, 11200000, 700000, ["The nine parts"], size=30, color=RGBColor(255, 255, 255),
         bold_first=True)
    for i, p in enumerate(BOOK["parts"][:9]):
        x = 400000 + (i % 3) * 3850000
        y = 1250000 + (i // 3) * 1850000
        n = len(p["chapters"])
        card(s, x, y, 3650000, 1700000, f"{i + 1}. {p['title']}", [f"{n} chapters. {p['intro']}"])

    # 5 a lab
    title_slide(prs, "Every module: read it, then do it", [
        "Each new chapter opens with a Start here box: plain words, time, what you need, the lab.",
        "Then the idea, worked numbers, and a step-by-step lab: every command and its expected output.",
        "What went wrong? A table of real beginner errors and their fixes.",
        "In the interview: lines to say aloud and practice questions with answers.",
        "starter.py is your exercise, solution.py the worked answer, the tests tell you when you are done:",
        "    python3 -m pytest handbook/labs/10a-lora",
    ])

    # 6 four clouds
    s = prs.slides.add_slide(prs.slide_layouts[6])
    band(s)
    text(s, 500000, 230000, 11200000, 700000, ["Four clouds, one structure"], size=30,
         color=RGBColor(255, 255, 255), bold_first=True)
    clouds = [("AWS", "Bedrock, SageMaker AI, IAM, PrivateLink, Knowledge Bases, Guardrails"),
              ("Google Cloud", "Vertex AI, Model Armor, VPC Service Controls, RAG Engine, Cloud Run"),
              ("Azure", "Microsoft Foundry, Entra ID, private endpoints, AI Search, Content Safety"),
              ("Oracle", "OCI Generative AI, compartments, dynamic groups, service gateway, Vault")]
    for i, (c, b) in enumerate(clouds):
        card(s, 400000 + i * 2900000, 1300000, 2750000, 2300000, c, [b])
    text(s, 500000, 3900000, 11200000, 2600000, [
        "Same headings on every cloud: identity, private networking, RAG, deploy, cost, governance, "
        "a Singapore bank reference architecture.",
        "Each lab writes secure Terraform and proves it with terraform test on mocked providers: "
        "no cloud account, nothing billed.",
        "Then DevOps on all four: Terraform, containers, EKS/GKE/AKS/OKE, GitOps and each cloud's native CI/CD.",
    ], size=16)

    # 7 production tracks
    s = prs.slides.add_slide(prs.slide_layouts[6])
    band(s)
    text(s, 500000, 230000, 11200000, 700000, ["Production AI tracks: six labs each"], size=30,
         color=RGBColor(255, 255, 255), bold_first=True)
    tracks = [("1. Production RAG", "Ingest with access rights, hybrid search, citations, injection screen, "
               "eval gate, API with auth and rate limits"),
              ("2. Agents and MCP", "Tool schemas, budgets, human approval for risky tools, retries and "
               "circuit breaker, an MCP server, hash-chained audit"),
              ("3. Fine-tune and serve", "Dataset with no leakage, LoRA training, base vs tuned eval, int8 "
               "quantization, OpenAI-style serving with canary and rollback"),
              ("4. LLMOps platform", "Gateway with team keys, budgets and quotas, fallback chains, traces "
               "and cost reports, prompt registry with auto rollback")]
    for i, (t, b) in enumerate(tracks):
        card(s, 400000 + (i % 2) * 5750000, 1250000 + (i // 2) * 2550000, 5550000, 2350000, t, [b])

    # 8 capstone and Singapore
    title_slide(prs, "Capstone: a policy assistant for a Singapore bank", [
        "One end-to-end project for an invented bank: discovery, scope, data, eval set, baseline app.",
        "Access rights by staff role, PII masking (NRIC, phone, email), audit log, refusal when unsure.",
        "An eval gate in CI, then deploy it on the cloud you pick with that cloud's Terraform lab.",
        "Backed by a chapter on PDPA, MAS TRM, the MAS AI risk guidelines, IMDA's GenAI framework and Malaysia's PDPA.",
        "Ends with a handover pack and a 10-minute interview presentation.",
    ])

    # 9 no cost
    title_slide(prs, "Runs on a laptop, for free", [
        "Models: fake and deterministic by default, or a local model with Ollama.",
        "Clouds: Terraform with mocked providers. You can run terraform plan with your own account. "
        "The course never applies.",
        "No GPU, no API key, no cloud bill to finish any lab.",
        "Three ways to read: GitHub, the course website, and one PDF book.",
    ])

    # 10 credits
    title_slide(prs, "Credits and licence", [
        "Original: The Forward Deployed Engineer Interview Handbook (843 pages) by Lilyan Aldimashki,",
        "github.com/lilyanAhmetoglu/fde-interview-handbook. Her chapters are kept and marked.",
        "Enhanced and polished for the community by Venugopal A.R. She does not endorse this edition.",
        "Text, figures and cover: CC BY-NC-SA 4.0. Free to share and adapt, not to sell, same licence.",
        "Code and labs: MIT.",
        "Repository: github.com/arvenugopal/fde-pilot-kit (folder handbook/)",
    ])

    OUT.parent.mkdir(exist_ok=True)
    prs.save(OUT)
    print(f"wrote {OUT.relative_to(ROOT.parent)} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
