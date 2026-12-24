"""Track 3 end to end: data, baseline, train, evaluate, quantize, serve.

    python3 handbook/labs/31c-finetune-and-serve/demo.py          # all
    python3 handbook/labs/31c-finetune-and-serve/demo.py --lab 3  # one

Output is deterministic. Files go to artifacts/ in this folder, or to
the folder in the env variable ARTIFACT_DIR.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import textwrap
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from pipeline import data, evaluate, models, quantize, train  # noqa: E402
from pipeline.cards import model_card  # noqa: E402
from pipeline.registry import Registry, canary_bucket  # noqa: E402

OUT = Path(os.environ.get("ARTIFACT_DIR", HERE / "artifacts"))
KEYS = ["json_valid", "category_macro_f1", "priority_exact",
        "product_exact", "all_fields_exact"]
DEMO_KEY = "tk-demo-key-not-secret"       # invented, lab only


def show(*parts) -> None:
    """print(), but long lines wrap at 76 so they fit a book page."""
    for line in " ".join(str(p) for p in parts).split("\n"):
        if len(line) > 76:
            line = textwrap.fill(line, 76, subsequent_indent="    ",
                                 break_long_words=False,
                                 break_on_hyphens=False)
        print(line)


def rel(p: Path) -> str:
    try:
        return str(Path(p).resolve().relative_to(HERE))
    except ValueError:
        return str(p)


def splits():
    d = OUT / "data"
    return [data.load_split(d, s) for s in ("train", "val", "test")]


def lab1(quiet=False):
    r = data.build(OUT / "data")
    if quiet:
        return r
    show("== Lab 1: dataset ==")
    show(f"raw rows {r['raw']}, duplicates removed "
          f"{r['duplicates_removed']}, kept {r['kept']}")
    show("pii masked:", ", ".join(f"{k}={v}" for k, v in
                                   r["pii_masked"].items()))
    show("sizes:", r["sizes"], "leaks:", r["leaks"])
    show("test categories:", r["categories"]["test"])
    same = all((OUT / "data" / f"{s}.jsonl").read_bytes()
               == (HERE / "data" / f"{s}.jsonl").read_bytes()
               for s in ("train", "val", "test"))
    show("matches shipped data/:", "yes" if same else "NO")
    before = data.generate()[3]["text"]
    show("before scrub:", before)
    show("after scrub: ", data.scrub_pii(before)[0])
    show("wrote", rel(OUT / "data" / "dataset_card.md"))
    return r


def lab2(quiet=False):
    _, _, test = splits()
    res = [evaluate.evaluate(m, test)
           for m in (models.RulesModel(), models.FakePromptModel())]
    if quiet:
        return res
    show("== Lab 2: baselines on the test split ==")
    show(evaluate.table(res, KEYS))
    for m in res:
        ok, why = evaluate.gate(m)
        show(f"gate {m['model']}: {'PASS' if ok else 'FAIL'}")
        for reason in why:
            show("   ", reason)
    bad = next(r for r in test if evaluate.parse_ticket(
        models.FakePromptModel().complete(
            evaluate.messages_for(r["text"]))) is None)
    raw = models.FakePromptModel().complete(
        evaluate.messages_for(bad["text"]))
    show("an invalid answer:", json.dumps(raw)[:70])
    return res


def lab3(quiet=False):
    tr, va, _ = splits()
    cfg = train.TrainConfig()
    r = train.train(tr, va, cfg, OUT)
    log = r["log"]
    cats = dict(sorted(Counter(x["ticket"]["category"]
                               for x in tr).items()))
    train.save_model(OUT / "models" / "v1", r["vocab"], r["merged"],
                     r["bias"], {"version": "v1",
                                 "train_categories": cats})
    train.save_model(OUT / "models" / "v0", r["vocab"], r["w0"],
                     r["bias"] * 0, {"version": "v0",
                                     "train_categories": cats})
    if quiet:
        return r
    show("== Lab 3: train a LoRA-style adapter ==")
    show(f"vocab {log['data']['vocab']} words, rank {cfg.rank}, "
          f"alpha {cfg.alpha}")
    show(f"trainable params {log['trainable_params']} of "
          f"{log['full_params']} "
          f"({100 * log['trainable_params'] / log['full_params']:.1f}%)")
    for h in log["history"]:
        show(f"  epoch {h['epoch']:>3}  train {h['train_loss']:.4f}"
              f"  val {h['val_loss']:.4f}")
    show(f"early stop at epoch {log['stopped_epoch']}, best epoch "
          f"{log['best_epoch']}, val loss {log['best_val_loss']}")
    show(evaluate.table([evaluate.evaluate(r["tuned_model"], va)],
                         KEYS).replace("tuned-lora   ", "tuned (val)  "))
    for f, info in r["adapter"]["files"].items():
        show(f"  checkpoint {f:<12} {info['bytes']:>5} bytes "
              f"sha256 {info['sha256'][:12]}")
    show("experiment log:", rel(OUT / "experiments" /
                                 f"{log['run_id']}.json"))
    return r


def lab4(quiet=False):
    r = lab3(quiet=True)
    data_report = lab1(quiet=True)
    _, _, test = splits()
    base = evaluate.evaluate(r["base_model"], test)
    tuned = evaluate.evaluate(r["tuned_model"], test)
    rules = evaluate.evaluate(models.RulesModel(), test)
    report = evaluate.compare(base, tuned, test)
    card = model_card("v1", r["log"], base, tuned, report, data_report)
    (OUT / "models" / "v1" / "MODEL_CARD.md").write_text(card)
    if quiet:
        return tuned
    show("== Lab 4: base vs tuned on the test split ==")
    show(evaluate.table([rules, base, tuned], KEYS))
    show("deltas tuned - base:", report["deltas"])
    show(f"better rows {len(report['better'])}, worse rows "
          f"{len(report['worse'])} {report['worse']}")
    vs_rules = evaluate.compare(rules, tuned, test)
    show("worse than rules:", vs_rules["worse"])
    for row_id in vs_rules["worse"]:
        row = next(x for x in test if x["id"] == row_id)
        pred = tuned["_preds"][test.index(row)]
        show(f"  {row_id}: {row['text'][:52]}")
        diff = {k: (row["ticket"][k], pred[k]) for k in
                ("category", "priority", "product")
                if row["ticket"][k] != pred[k]}
        show(f"       gold vs tuned: {diff}")
    ok, why = evaluate.gate(tuned)
    show("gate tuned:", "PASS" if ok else f"FAIL {why}")
    show("wrote", rel(OUT / "models" / "v1" / "MODEL_CARD.md"))
    return tuned


def lab5(quiet=False):
    r = lab3(quiet=True)
    _, _, test = splits()
    w = r["merged"]
    float_preds = r["tuned_model"].predict([x["text"] for x in test])
    rows = [evaluate.evaluate(r["tuned_model"], test)]
    sizes = {"float32": w.size * 4}
    for bits in (8, 4):
        q, s = quantize.quantize_int8(w, bits)
        m = models.LinearTicketModel(r["vocab"], quantize.dequantize(q, s),
                                     r["bias"], f"int{bits}")
        ev = evaluate.evaluate(m, test)
        ev["agree"] = sum(a == b for a, b in
                          zip(float_preds, ev["_preds"])) / len(test)
        ev["err"] = quantize.error_stats(w, bits)["max_abs_error"]
        rows.append(ev)
        sizes[f"int{bits}"] = q.size * bits // 8 + s.size * 4
    man = quantize.save_int8(OUT / "models" / "v2", r["vocab"], w,
                             r["bias"], {"version": "v2",
                                         "train_categories":
                                         train.verify(OUT / "models" /
                                                      "v1")[
                                             "train_categories"]})
    if quiet:
        return rows
    show("== Lab 5: quantize the tuned weights ==")
    show(evaluate.table(rows, KEYS))
    for ev in rows[1:]:
        show(f"{ev['model']}: agrees with float32 on "
              f"{ev['agree']:.1%} of rows, max weight error "
              f"{ev['err']:.4f}")
    for k, v in sizes.items():
        show(f"  W as {k:<8} {v:>6} bytes "
              f"({v / sizes['float32']:.0%} of float32)")
    show("saved int8 model", rel(OUT / "models" / "v2"),
          "W_q.npy sha256", man["files"]["W_q.npy"]["sha256"][:12])
    return rows


def lab6(quiet=False):
    lab4(quiet=True)
    lab5(quiet=True)
    _, _, test = splits()
    from fastapi.testclient import TestClient
    from pipeline.config import Settings
    from pipeline.serve import create_app

    reg_path = OUT / "registry.json"
    if reg_path.exists():
        reg_path.unlink()
    reg = Registry(reg_path, clock=lambda: 0)
    for version, notes in (("v0", "base, no adapter"),
                           ("v1", "LoRA r4 float32"),
                           ("v2", "LoRA r4 int8")):
        folder = OUT / "models" / version
        model = train.load_model(folder, version)
        reg.register(version, folder, evaluate.evaluate(model, test),
                     notes)
    show("== Lab 6: registry, canary and serving ==")
    ok, why = reg.promote("v0")
    show("promote v0:", "ok" if ok else "refused")
    for reason in why:
        show("   ", reason)
    ok, _ = reg.promote("v1")
    show("promote v1:", "ok" if ok else "refused")
    reg.set_canary(20)
    reg.save()
    show("\n".join(reg.summary()))

    env = {"TICKET_REGISTRY": str(reg_path),
           "TICKET_API_KEY_SHA256":
           hashlib.sha256(DEMO_KEY.encode()).hexdigest(),
           "TICKET_LOG_LEVEL": "WARNING"}
    client = TestClient(create_app(Settings.from_env(env)))
    auth = {"Authorization": f"Bearer {DEMO_KEY}"}
    show("GET /healthz", client.get("/healthz").json())
    show("GET /readyz", client.get("/readyz").json())
    body = {"model": "ticket-tagger", "user": "cust-0001", "messages": [
        {"role": "user", "content": "Someone used my visa card at a "
         "hotel in Bangkok. Call me on 9123 4567."}]}
    show("no key ->", client.post("/v1/chat/completions",
                                   json=body).status_code)
    resp = client.post("/v1/chat/completions", json=body, headers=auth)
    show("chat ->", resp.status_code, "route",
          resp.headers["x-route"], "version",
          resp.headers["x-model-version"])
    show("  content:", resp.json()["choices"][0]["message"]["content"])
    routes = Counter()
    for i in range(200):
        msg = test[i % len(test)]["text"]
        b = {"model": "ticket-tagger", "user": f"cust-{i:04d}",
             "messages": [{"role": "user", "content": msg}]}
        routes[client.post("/v1/chat/completions", json=b,
                           headers=auth).headers["x-route"]] += 1
    show("200 users ->", dict(sorted(routes.items())))
    again = [client.post("/v1/chat/completions", json={
        **body, "user": "cust-0007"}, headers=auth).headers["x-route"]
        for _ in range(3)]
    show("cust-0007 three times ->", again,
          "bucket", canary_bucket("cust-0007"))
    long_body = {**body, "messages": [{"role": "user",
                                       "content": "x" * 2500}]}
    show("too long ->", client.post("/v1/chat/completions",
                                     json=long_body,
                                     headers=auth).status_code)
    lines = [ln for ln in client.get("/metrics").text.splitlines()
             if ln.startswith(("ticket_requests_total",
                               "ticket_pii_masked_total"))]
    show("metrics:")
    for ln in lines:
        show("  ", ln)
    d = client.get("/admin/drift", headers=auth).json()
    show(f"drift after {d['requests']} requests: psi {d['psi']} "
          f"-> {d['status']}")
    for _ in range(150):                       # a fraud wave
        client.post("/v1/chat/completions", json=body, headers=auth)
    d = client.get("/admin/drift", headers=auth).json()
    show(f"drift after a fraud wave: psi {d['psi']} -> {d['status']}")
    reg = Registry(reg_path, clock=lambda: 0)
    reg.promote("v2")
    reg.save()
    client.post("/admin/reload", headers=auth)
    show("after promote v2:", client.get("/readyz").json()["production"])
    back = reg.rollback()
    reg.save()
    show("rollback ->", back, "| reload:",
          client.post("/admin/reload", headers=auth).json())
    show("\n".join(Registry(reg_path).summary()))


LABS = {1: lab1, 2: lab2, 3: lab3, 4: lab4, 5: lab5, 6: lab6}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--lab", type=int, choices=sorted(LABS))
    p.add_argument("--clean", action="store_true",
                   help="delete the artifacts folder first")
    args = p.parse_args()
    if args.clean and OUT.exists():
        shutil.rmtree(OUT)
    if args.lab:
        for n in range(1, args.lab):    # earlier steps, quietly
            LABS[n](quiet=True)
        LABS[args.lab]()
        return
    for n, fn in LABS.items():
        if n > 1:
            show()
        fn()


if __name__ == "__main__":
    main()
