"""The `fde` command."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import APP_KINDS, __version__


def _pilot(path: str):
    from .config import load

    return load(path)


def _model_override(args, pilot):
    from .llm import make_llm

    if getattr(args, "model", None):
        provider, _, name = args.model.partition(":")
        spec = dict(pilot["model"]) if provider == pilot["model"]["provider"] else {}
        for c in pilot["candidates"]:
            if c.get("provider") == provider and c.get("name") == name:
                spec = dict(c)
        spec.update({"provider": provider, "name": name or spec.get("name", "")})
        return make_llm(spec)
    return None


def cmd_new(args) -> int:
    from .scaffold import create

    files = create(args.kind, Path(args.dir), cloud=args.cloud, region=args.region, force=args.force)
    print(f"Created {args.dir} ({len(files)} files). Next: fde eval {args.dir}")
    return 0


def cmd_discover(args) -> int:
    from .discovery import markdown, score_intake

    if args.action == "template":
        src = Path(__file__).parent / "templates" / "intake.yaml"
        Path(args.path).write_text(src.read_text())
        print(f"Wrote {args.path}. Fill it in with the customer, then: fde discover score {args.path}")
        return 0
    result = score_intake(Path(args.path))
    md = markdown(result)
    if args.out:
        Path(args.out).write_text(md)
        Path(args.out).with_suffix(".json").write_text(json.dumps(result, indent=2))
    print(md)
    return 0


def cmd_ask(args) -> int:
    from .apps import build_app

    pilot = _pilot(args.pilot)
    app = build_app(pilot, llm=_model_override(args, pilot))
    text = args.text
    if pilot.app == "extractor" and Path(text).is_file():
        text = Path(text).read_text(encoding="utf-8")
    res = app.run(text, user="cli")
    if args.json:
        print(json.dumps(res.to_dict(), indent=2, default=str))
        return 0
    out = res.output
    print(json.dumps(out, indent=2, default=str) if isinstance(out, dict) else out)
    for i, c in enumerate(res.citations, 1):
        print(f"  [{i}] {c['title']} ({c['source']})")
    if res.tools:
        print("  tools: " + ", ".join(t["tool"] for t in res.tools))
    return 0


def cmd_eval(args) -> int:
    from .evals.runner import gate, run_eval, save_baseline

    pilot = _pilot(args.pilot)
    rep = run_eval(
        pilot, llm=_model_override(args, pilot), dataset=Path(args.dataset) if args.dataset else None
    )
    rd = pilot.reports_dir
    name = args.report_name or ("eval-latest" if not args.dataset else f"eval-{Path(args.dataset).stem}")
    (rd / f"{name}.json").write_text(rep.to_json())
    (rd / f"{name}.md").write_text(rep.markdown())
    m = rep.metrics
    print(
        f"{pilot.name}: score {m['score']:.3f}, pass rate {m['pass_rate']:.0%} on {m['n']} items, "
        f"p95 {m['latency_p95_ms']:.0f} ms, model {rep.model}"
    )
    print(f"Report: {rd / (name + '.md')}")
    if args.save_baseline:
        save_baseline(rep, pilot.path(pilot["evals"]["baseline"]))
        print(f"Baseline saved to {pilot['evals']['baseline']}")
    if args.gate:
        ok, msgs = gate(rep, pilot)
        for msg in msgs:
            print(("PASS " if ok else "FAIL ") + msg)
        return 0 if ok else 1
    return 0


def cmd_evals_draft(args) -> int:
    from .evals.builder import build, write
    from .llm import make_llm

    pilot = _pilot(args.pilot)
    llm = make_llm(pilot["model"]) if not args.model else _model_override(args, pilot)
    items = build(pilot, llm=llm, per_doc=args.per_doc)
    out = Path(args.out) if args.out else pilot.path("evals/draft.yaml")
    write(items, out)
    print(f"Drafted {len(items)} items into {out}. Review them with the customer before using them.")
    return 0


def cmd_pick(args) -> int:
    from .picker import pick

    pilot = _pilot(args.pilot)
    result = pick(pilot)
    rd = pilot.reports_dir
    (rd / "model-pick.json").write_text(result.to_json())
    md = result.markdown(pilot["business"]["currency"])
    (rd / "model-pick.md").write_text(md)
    print(md)
    return 0 if result.recommended else 1


def cmd_handover(args) -> int:
    from .handover import generate

    pilot = _pilot(args.pilot)
    files = generate(pilot, Path(args.out) if args.out else None)
    for f in files:
        print(f"wrote {f}")
    return 0


def cmd_serve(args) -> int:
    try:
        import uvicorn
    except ImportError:
        print('install the extra: pip install "fde-pilot-kit[serve]"', file=sys.stderr)
        return 2
    from .server import create_app

    uvicorn.run(create_app(args.pilot), host=args.host, port=args.port)
    return 0


def cmd_audit(args) -> int:
    from .guardrails import verify

    ok, n, msg = verify(args.path)
    print(("OK " if ok else "TAMPERED ") + msg)
    return 0 if ok else 1


def cmd_guard(args) -> int:
    from .guardrails import mask, screen

    v = screen(args.text)
    m = mask(args.text)
    print(
        json.dumps(
            {
                "injection": {"score": v.score, "flagged": v.flagged, "reasons": v.reasons},
                "pii": m.kinds,
                "masked": m.text,
            },
            indent=2,
        )
    )
    return 1 if v.flagged else 0


def _course_dir() -> Path:
    here = Path.cwd() / "course"
    if here.is_dir():
        return here
    return Path(__file__).resolve().parents[2] / "course"


def cmd_learn(args) -> int:
    course = _course_dir()
    modules = sorted(p for p in course.glob("[0-9][0-9]-*") if p.is_dir())
    if not modules:
        print("no course folder found; run this from the repository root", file=sys.stderr)
        return 2
    if args.action == "list":
        for m in modules:
            title = (m / "README.md").read_text().splitlines()[0].lstrip("# ").strip()
            print(f"{m.name[:2]}  {title}")
        return 0
    match = [m for m in modules if m.name.startswith(str(args.module).zfill(2))]
    if not match:
        print(f"no module {args.module}", file=sys.stderr)
        return 2
    import subprocess

    return subprocess.call(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(match[0] / "checks")]
    )


def cmd_demo(args) -> int:
    """Run the full flow on a pilot: eval, model pick, handover."""
    rc = cmd_eval(
        argparse.Namespace(
            pilot=args.pilot, model=None, dataset=None, save_baseline=False, gate=True, report_name=None
        )
    )
    cmd_pick(argparse.Namespace(pilot=args.pilot))
    cmd_handover(argparse.Namespace(pilot=args.pilot, out=None))
    return rc


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="fde", description="Forward deployed engineering toolkit for AI pilots.")
    p.add_argument("--version", action="version", version=f"fde-pilot-kit {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("new", help="create a pilot folder from a starter app")
    s.add_argument("kind", choices=APP_KINDS)
    s.add_argument("dir")
    s.add_argument("--cloud", default="aws", choices=["aws", "gcp", "azure"])
    s.add_argument("--region")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_new)

    s = sub.add_parser("discover", help="use case intake and scoring")
    s.add_argument("action", choices=["template", "score"])
    s.add_argument("path")
    s.add_argument("--out")
    s.set_defaults(fn=cmd_discover)

    for name, fn, helptext in (("ask", cmd_ask, "send one request to the pilot app"),):
        s = sub.add_parser(name, help=helptext)
        s.add_argument("pilot")
        s.add_argument("text", help="question, message, or a file path for the extractor")
        s.add_argument("--model", help="provider:name, overrides pilot.yaml")
        s.add_argument("--json", action="store_true")
        s.set_defaults(fn=fn)

    s = sub.add_parser("eval", help="run the eval set; --gate for CI")
    s.add_argument("pilot")
    s.add_argument("--model")
    s.add_argument("--dataset")
    s.add_argument("--gate", action="store_true")
    s.add_argument("--save-baseline", action="store_true")
    s.add_argument(
        "--report-name",
        help="file name under reports/ (default eval-latest, or eval-<dataset> with --dataset)",
    )
    s.set_defaults(fn=cmd_eval)

    s = sub.add_parser("evals", help="draft eval items from the customer's documents")
    s.add_argument("action", choices=["draft"])
    s.add_argument("pilot")
    s.add_argument("--model")
    s.add_argument("--per-doc", type=int, default=2)
    s.add_argument("--out")
    s.set_defaults(fn=cmd_evals_draft)

    s = sub.add_parser("pick", help="compare candidate models on the eval set")
    s.add_argument("pilot")
    s.set_defaults(fn=cmd_pick)

    s = sub.add_parser("handover", help="generate the handover pack")
    s.add_argument("pilot")
    s.add_argument("--out")
    s.set_defaults(fn=cmd_handover)

    s = sub.add_parser("serve", help="run the HTTP service")
    s.add_argument("pilot")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8080)
    s.set_defaults(fn=cmd_serve)

    s = sub.add_parser("audit", help="verify an audit log's hash chain")
    s.add_argument("action", choices=["verify"])
    s.add_argument("path")
    s.set_defaults(fn=cmd_audit)

    s = sub.add_parser("guard", help="screen a piece of text for injection and PII")
    s.add_argument("text")
    s.set_defaults(fn=cmd_guard)

    s = sub.add_parser("learn", help="the course: list modules or check an exercise")
    s.add_argument("action", choices=["list", "check"])
    s.add_argument("module", nargs="?", default="01")
    s.set_defaults(fn=cmd_learn)

    s = sub.add_parser("demo", help="eval with gate, model pick and handover in one go")
    s.add_argument("pilot")
    s.set_defaults(fn=cmd_demo)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except (ValueError, FileExistsError, FileNotFoundError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
