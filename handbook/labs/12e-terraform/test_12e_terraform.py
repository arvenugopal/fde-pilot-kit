"""Tests for the Terraform lab: the plan reader and the HCL files."""

import json
import re
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
TF = HERE / "terraform"


def sample():
    return json.loads((HERE / "sample_plan.json").read_text())


@pytest.mark.parametrize("actions,word", [
    (["create"], "create"), (["update"], "update"),
    (["delete"], "delete"), (["no-op"], "no-op"), (["read"], "read"),
    (["delete", "create"], "replace"), (["create", "delete"], "replace"),
])
def test_action_of(lab, actions, word):
    assert lab.action_of(actions) == word


def test_unknown_action_is_an_error(lab):
    with pytest.raises(ValueError):
        lab.action_of(["explode"])


def test_counts_of_the_sample_plan(lab):
    counts = lab.parse_plan_json(sample())["counts"]
    assert counts == {"create": 1, "update": 1, "delete": 1,
                      "replace": 2, "read": 1, "no-op": 1}


def test_risky_changes_are_deletes_and_replaces(lab):
    risky = lab.risky_changes(lab.parse_plan_json(sample()))
    assert len(risky) == 3
    assert risky[0].startswith("REPLACE")
    assert "aws_db_instance.vectors" in risky[0]
    assert "replace_because_cannot_update" in risky[0]
    assert any("DELETE" in r and "old_admin" in r for r in risky)


def test_empty_plan_is_safe(lab):
    summary = lab.parse_plan_json({"resource_changes": []})
    assert lab.risky_changes(summary) == []
    assert sum(summary["counts"].values()) == 0


# ---- checks on the Terraform files (no Terraform needed) ----

def test_every_required_file_exists():
    for name in ["versions.tf", "main.tf", "variables.tf", "outputs.tf",
                 "tests/plan.tftest.hcl", "modules/naming/main.tf",
                 "modules/naming/variables.tf",
                 "modules/naming/outputs.tf"]:
        assert (TF / name).exists(), name


def test_providers_are_pinned_and_need_no_account():
    text = (TF / "versions.tf").read_text()
    sources = re.findall(r'source\s*=\s*"([^"]+)"', text)
    assert sorted(sources) == ["hashicorp/local", "hashicorp/random"]
    assert '"~> 3.6"' in text and '"~> 2.5"' in text


def test_test_file_mocks_and_plans_only():
    text = (TF / "tests" / "plan.tftest.hcl").read_text()
    assert 'mock_provider "random"' in text
    assert 'mock_provider "local"' in text
    runs = re.findall(r'^run "', text, re.M)
    assert len(runs) == len(re.findall(r"^  command = plan$", text, re.M))
    assert "expect_failures" in text


def test_hcl_has_balanced_braces_and_no_tabs():
    for path in TF.rglob("*"):
        if path.is_file():
            text = path.read_text()
            assert text.count("{") == text.count("}"), path
            assert "\t" not in text, path
