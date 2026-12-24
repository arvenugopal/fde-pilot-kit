"""Tests for lab 24a.

    python3 -m pytest handbook/labs/24a-cloud-design
    LAB=solution python3 -m pytest handbook/labs/24a-cloud-design
"""

from pathlib import Path

import pytest
import yaml

HERE = Path(__file__).resolve().parent
SG = {"ap-southeast-1", "asia-southeast1", "southeastasia",
      "ap-singapore-1", "ap-singapore-2"}


def test_capacity_bank_case(lab):
    out = lab.capacity(20_000, 0.2, 4, 3_000, 300)
    assert out == {
        "active_users": 4_000,
        "requests_per_hour": 16_000,
        "requests_per_second": 4.44,
        "tokens_per_minute_in": 800_000,
        "tokens_per_minute_out": 80_000,
        "tokens_per_minute": 880_000,
    }


def test_capacity_scales_linearly(lab):
    a = lab.capacity(1_800, 0.5, 2, 1_000, 100)
    b = lab.capacity(3_600, 0.5, 2, 1_000, 100)
    assert b["requests_per_hour"] == 2 * a["requests_per_hour"]
    assert b["tokens_per_minute"] == 2 * a["tokens_per_minute"]


def test_capacity_one_request_per_second(lab):
    out = lab.capacity(3_600, 1.0, 1, 100, 10)
    assert out["requests_per_second"] == 1.0
    assert out["tokens_per_minute_in"] == 6_000


def test_pick_services_known(lab):
    out = lab.pick_services("gcp", ["guardrails", "vector_store"])
    assert out["guardrails"] == "Model Armor"
    assert "Vector Search" in out["vector_store"]


def test_pick_services_unknown_need(lab):
    out = lab.pick_services("aws", ["model", "quantum_router"])
    assert out["quantum_router"] == "not in table"
    assert "Bedrock" in out["model"]


def test_pick_services_unknown_cloud(lab):
    with pytest.raises(ValueError):
        lab.pick_services("ibm", ["model"])


def test_every_cloud_has_every_need():
    table = yaml.safe_load((HERE / "services.yaml").read_text())
    needs = set(table["services"]["aws"])
    for cloud, row in table["services"].items():
        assert set(row) == needs, cloud


def designs():
    return yaml.safe_load((HERE / "designs.yaml").read_text())["designs"]


def test_drafts_have_findings(lab):
    d = designs()
    aws = lab.residency_check(d["aws_draft"], SG)
    assert len(aws) == 3
    assert any("backup in ap-southeast-2" in f for f in aws)
    azure = lab.residency_check(d["azure_draft"], SG)
    assert azure == [
        "Content Safety: no region given",
        "OpenAI GlobalStandard: global routing may leave the allowed "
        "regions",
    ]


def test_final_designs_are_clean(lab):
    d = designs()
    for name in ["aws", "gcp", "azure", "oracle"]:
        assert lab.residency_check(d[name], SG) == [], name


def test_wrong_region_is_found(lab):
    design = {"components": [
        {"name": "db", "region": "us-east-1", "routing": "in-region"}]}
    assert lab.residency_check(design, SG) == [
        "db: region us-east-1 not allowed"]
