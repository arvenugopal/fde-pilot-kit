"""Tests for the CI/CD lab: all five real pipelines pass the checks."""

import importlib.util
import textwrap
from pathlib import Path

import pytest
import yaml

HERE = Path(__file__).resolve().parent
PIPELINES = sorted((HERE / "pipelines").glob("*.y*ml"))
ORDER = ["lint", "test", "eval", "build", "scan", "push", "sign",
         "deploy"]


def load(name):
    spec = importlib.util.spec_from_file_location(
        f"lab12h_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def names(stages):
    return [s["stage"] for s in stages]


def test_there_are_five_pipeline_files():
    assert [p.name for p in PIPELINES] == [
        "azure-pipelines.yml", "buildspec.yml", "cloudbuild.yaml",
        "github-actions.yml", "oci-build_spec.yaml"]


@pytest.mark.parametrize("path", PIPELINES, ids=lambda p: p.name)
def test_real_pipelines_have_zero_findings(lab, path):
    assert lab.check_pipeline(lab.pipeline_stages(path)) == []


@pytest.mark.parametrize("path", PIPELINES, ids=lambda p: p.name)
def test_stages_come_in_the_safe_order(lab, path):
    got = [n for n in names(lab.pipeline_stages(path)) if n in ORDER]
    firsts = [got.index(n) for n in ORDER if n in got]
    assert firsts == sorted(firsts)
    assert {"lint", "test", "eval", "build", "scan"} <= set(got)


def test_bad_pipeline_breaks_every_rule(lab):
    found = lab.check_pipeline(
        lab.pipeline_stages(HERE / "samples" / "bad-buildspec.yml"))
    assert sorted({f["rule"] for f in found}) == ["P001", "P002", "P003",
                                                   "P004"]
    assert len([f for f in found if f["rule"] == "P004"]) == 2


@pytest.mark.parametrize("text,stage", [
    ("docker build -t app:1 .", "build"),
    ("trivy image --exit-code 1 app:1", "scan"),
    ("cosign sign --yes app@sha256:abc", "sign"),
    ("python3 eval_gate.py --min-pass-rate 0.9", "eval"),
    ("kubectl -n x rollout undo deploy/app", "rollback"),
    ("curl -fsS http://app/healthz", "smoke"),
    ("pip install -r requirements.txt", "other"),
])
def test_classify(lab, text, stage):
    assert lab.classify(text) == stage


@pytest.mark.parametrize("line,bad", [
    ("MODEL_API_KEY: sk-live-1234567890abcdefghij", True),
    ("DB_PASSWORD=hunter2hunter2", True),
    ("MODEL_API_KEY: $(MODEL_API_KEY)", False),
    ("GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}", False),
    ("API_KEY: arn:aws:secretsmanager:ap-southeast-1:1:secret:k", False),
    ("docker login --username AWS --password-stdin reg", False),
])
def test_secret_check(lab, line, bad):
    stages = [{"stage": "other", "name": "env", "text": line}]
    assert bool(lab.check_pipeline(stages)) is bad


def test_github_secrets_in_env_are_found(lab, tmp_path):
    wf = tmp_path / "wf.yml"
    wf.write_text(textwrap.dedent("""\
        on: push
        jobs:
          a:
            runs-on: ubuntu-latest
            env:
              HF_TOKEN: hf_abcdefghijklmnop
            steps:
              - run: echo hi
        """))
    found = lab.check_pipeline(lab.pipeline_stages(wf))
    assert [f["rule"] for f in found] == ["P004"]


# ---- helpers that do not depend on your code ----

def test_argo_application_points_at_a_real_overlay():
    app = yaml.safe_load((HERE / "argocd" / "application.yaml").read_text())
    assert app["kind"] == "Application"
    assert app["spec"]["syncPolicy"]["automated"] == {"prune": True,
                                                      "selfHeal": True}
    repo_root = HERE.parents[2]
    overlay = repo_root / app["spec"]["source"]["path"]
    assert (overlay / "kustomization.yaml").exists()


def test_eval_gate_passes_and_blocks(tmp_path):
    gate = load("eval_gate")
    assert gate.main([]) == 0
    worse = tmp_path / "golden.yaml"
    worse.write_text("- question: How many days of annual leave?\n"
                     "  source: HR-99\n")
    assert gate.main(["--golden", str(worse)]) == 1


def test_set_image_pins_a_digest():
    helper = load("set_image")
    text = (HERE.parent / "12g-kubernetes" / "k8s" / "overlays" / "eks"
            / "kustomization.yaml").read_text()
    ref = "reg.example.com/policy-assistant@sha256:" + "c" * 64
    out = helper.set_image(text, ref)
    k = yaml.safe_load(out)
    assert k["images"][0] == {"name": "policy-assistant",
                              "newName": "reg.example.com/policy-assistant",
                              "digest": "sha256:" + "c" * 64}
    assert out.count("\n#") == text.count("\n#")      # comments kept
    with pytest.raises(ValueError):
        helper.set_image(text, "reg.example.com/policy-assistant:latest")
