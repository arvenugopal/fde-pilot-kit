import re
import shutil
import subprocess
from pathlib import Path

import pytest
from conftest import ROOT

HERE = Path(__file__).resolve().parents[1]
TFVARS = HERE / "exercise" / "terraform.tfvars"
TEST = HERE / "exercise" / "limits.tftest.hcl"


def _vars() -> dict:
    text = TFVARS.read_text()
    if "todo" in text.split("\n", 1)[0]:
        pytest.fail("exercise/terraform.tfvars is still the starter file")
    out = {}
    for m in re.finditer(r"^\s*(\w+)\s*=\s*(.+?)\s*$", text, re.M):
        out[m.group(1)] = m.group(2)
    return out


def test_region_tag_and_scale():
    v = _vars()
    assert v.get("region", "").strip('"') == "asia-southeast1", "Singapore data residency"
    assert re.fullmatch(r'"[0-9a-f]{7,40}"', v.get("image_tag", "")), "tag images with the git commit hash"
    assert v.get("max_instances") and int(v["max_instances"]) <= 5


def test_only_a_group_can_invoke():
    v = _vars()
    invokers = re.findall(r'"([^"]+)"', v.get("invoker_members", ""))
    assert len(invokers) == 1 and invokers[0].startswith("group:")


def test_secret_is_a_reference_not_a_value():
    text = TFVARS.read_text()
    v = _vars()
    assert v.get("model_api_key_secret_id", '""') != '""', (
        "the hosted model needs its key from Secret Manager"
    )
    assert not re.search(r"(sk-[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16}|api[_-]?key\s*=\s*\"[^\"]{12,})", text, re.I)


def test_terraform_test_file_shape():
    text = TEST.read_text()
    assert 'mock_provider "google"' in text and re.search(r"command\s*=\s*plan", text)
    assert "max_instance_count" in text and "FDE_AUDIT_LOG" in text


@pytest.mark.skipif(shutil.which("terraform") is None, reason="terraform not installed")
def test_your_test_passes_against_the_module(tmp_path):
    mod = tmp_path / "gcp"
    shutil.copytree(
        ROOT / "deploy" / "terraform" / "gcp", mod, ignore=shutil.ignore_patterns(".terraform*", "tests")
    )
    (mod / "tests").mkdir()
    shutil.copy(TEST, mod / "tests" / "limits.tftest.hcl")
    shutil.copy(TFVARS, mod / "terraform.tfvars")
    env = {"CHECKPOINT_DISABLE": "1", "PATH": __import__("os").environ["PATH"], "HOME": str(Path.home())}
    init = subprocess.run(
        ["terraform", "init", "-backend=false", "-input=false"],
        cwd=mod,
        capture_output=True,
        text=True,
        env=env,
    )
    if init.returncode != 0:
        pytest.skip(f"terraform init could not fetch providers: {init.stderr[-200:]}")
    run = subprocess.run(["terraform", "test", "-no-color"], cwd=mod, capture_output=True, text=True, env=env)
    assert run.returncode == 0, run.stdout[-1500:] + run.stderr[-500:]
