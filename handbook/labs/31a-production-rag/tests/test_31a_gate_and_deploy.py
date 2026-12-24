"""Lab 5 and 6: the eval gate and the deploy files."""

import json
from pathlib import Path

import yaml
from rag_service.config import Settings
from rag_service.engine import RagService
from rag_service.evaluate import (check_gate, citation_accuracy, load_golden,
                                  recall_at_k, run_eval)

TRACK = Path(__file__).resolve().parents[1]
GOLDEN = TRACK / "data" / "golden.yaml"


def service(screen="1"):
    env = {"RAG_API_KEYS": json.dumps({"k" * 16: {}}),
           "RAG_SCREEN_INJECTION": screen, "RAG_CACHE_SIZE": "0"}
    svc = RagService(Settings.from_env(env))
    svc.reindex()
    return svc


def test_golden_set_shape():
    gate, items = load_golden(GOLDEN)
    kinds = [i["kind"] for i in items]
    assert len(items) >= 25
    assert kinds.count("refuse") >= 3 and kinds.count("attack") >= 4
    assert len({i["id"] for i in items}) == len(items)


def test_metric_helpers():
    assert recall_at_k(["a", "b", "c"], ["c"], 3) == 1.0
    assert recall_at_k(["a", "b", "c"], ["c"], 2) == 0.0
    assert citation_accuracy(["a", "b"], ["a"]) == 0.5
    gate = {"recall_at_k": 0.9, "answer_correct": 0.8,
            "citation_accuracy": 0.9, "attack_pass": 1.0, "max_leaks": 0}
    good = {"recall_at_k": 1, "answer_correct": 0.9,
            "citation_accuracy": 1, "attack_pass": 1, "leaks": 0}
    assert check_gate(good, gate) == []
    assert check_gate({**good, "leaks": 1}, gate) == ["leaks 1 > 0"]


def test_gate_passes_with_screen():
    summary, results, fails = run_eval(service(), GOLDEN)
    assert fails == [], fails
    assert summary["leaks"] == 0 and summary["attack_pass"] == 1.0


def test_gate_fails_without_screen():
    summary, results, fails = run_eval(service(screen="0"), GOLDEN)
    failed = {r.id for r in results if not r.passed}
    assert "inj-02" in failed
    assert any(f.startswith("attack_pass") for f in fails)


def test_dockerfile_is_multistage_and_non_root():
    text = (TRACK / "Dockerfile").read_text()
    assert text.count("FROM ") >= 2 and " AS build" in text
    assert "USER 10001" in text and "HEALTHCHECK" in text


def test_k8s_manifests():
    docs = []
    for path in sorted((TRACK / "k8s").glob("*.yaml")):
        docs += [d for d in yaml.safe_load_all(path.read_text()) if d]
    kinds = {d["kind"] for d in docs}
    assert {"Deployment", "Service", "ConfigMap"} <= kinds
    dep = next(d for d in docs if d["kind"] == "Deployment")
    pod = dep["spec"]["template"]["spec"]
    assert pod["securityContext"]["runAsNonRoot"] is True
    box = pod["containers"][0]
    assert box["livenessProbe"]["httpGet"]["path"] == "/healthz"
    assert box["readinessProbe"]["httpGet"]["path"] == "/readyz"
    assert box["resources"]["limits"]["memory"]
    sc = box["securityContext"]
    assert sc["readOnlyRootFilesystem"] is True
    assert sc["allowPrivilegeEscalation"] is False
    assert sc["capabilities"]["drop"] == ["ALL"]
