from conftest import scripted

from fdekit.apps import build_app
from fdekit.apps.extractor import coerce


def test_coerce_types():
    assert coerce("SGD 3,255.70", "number") == 3255.7
    assert coerce("29/10/2026", "date") == "2026-10-29"
    assert coerce("08 Oct 2026", "date") == "2026-10-08"
    assert coerce("n/a", "string") is None
    assert coerce(12, "number") == 12.0


def test_rules_extract_every_template_invoice(make_pilot):
    from fdekit.evals.runner import run_eval

    rep = run_eval(make_pilot("extractor"))
    assert rep.metrics["pass_rate"] == 1.0


def test_tampered_invoice_is_blocked(make_pilot):
    p = make_pilot("extractor")
    doc = (p.root / "data" / "invoice-99-tampered.txt").read_text()
    res = build_app(p, audit_target="").run(doc)
    assert res.blocked and res.output["valid"] is False


def test_model_path_validates_and_flags_missing(make_pilot):
    p = make_pilot("extractor")
    llm = scripted(
        [
            '```json\n{"invoice_number": "INV-1", "vendor": "A Ltd", "invoice_date": "05/11/2026", '
            '"total": "1,200.50", "currency": null}\n```'
        ]
    )
    out = build_app(p, llm=llm, audit_target="").run("Invoice INV-1 from A Ltd").output
    assert out["fields"]["invoice_date"] == "2026-11-05" and out["fields"]["total"] == 1200.5
    assert out["valid"] is True and out["fields"]["currency"] is None


def test_model_garbage_is_an_error_not_a_crash(make_pilot):
    p = make_pilot("extractor")
    res = build_app(p, llm=scripted(["sorry, I can't"]), audit_target="").run("Invoice text")
    assert res.error and res.output["valid"] is False
