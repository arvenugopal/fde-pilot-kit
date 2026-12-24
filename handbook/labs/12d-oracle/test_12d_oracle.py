"""Tests for lab 12d (Oracle track). No network, no OCI account.

    python3 -m pytest handbook/labs/12d-oracle
    LAB=solution python3 -m pytest handbook/labs/12d-oracle
"""

from pathlib import Path

import pytest


def rules(findings):
    return [f["rule"] for f in findings]


def test_on_demand_is_billed_by_characters(lab):
    cost = lab.estimate_monthly_cost(
        requests_per_day=100, prompt_chars=900, response_chars=100,
        price_per_10k_chars=1.0)
    # 100 x 30 x 1,000 characters = 3,000,000 = 300 blocks of 10,000
    assert cost["on_demand"] == 300.0
    assert cost["total"] == 300.0


def test_dedicated_cluster_is_paid_per_unit_hour(lab):
    cost = lab.estimate_monthly_cost(
        0, 0, 0, 0.0, cluster_units=24.04, cluster_replicas=3,
        unit_hour_price=1.0, days=31)
    # the docs' own example: 744 h x 3 replicas x 24.04 = 53,657.28
    assert cost["dedicated"] == 53657.28
    assert cost["on_demand"] == 0.0


def test_embeddings_are_added(lab):
    cost = lab.estimate_monthly_cost(
        0, 0, 0, 0.0, embed_chars_per_month=11_904_000,
        embed_price_per_10k_chars=0.5)
    assert cost["embeddings"] == 595.2
    assert cost["total"] == 595.2


def test_negative_counts_are_rejected(lab):
    with pytest.raises(ValueError):
        lab.estimate_monthly_cost(10, -1, 10, 1.0)


def test_parse_simple_statement(lab):
    p = lab.parse_statement(
        "allow dynamic-group app-dg to use generative-ai-chat "
        "in compartment ai")
    assert p["subject_type"] == "dynamic-group"
    assert p["subject"] == "app-dg"
    assert p["verb"] == "use"
    assert p["resource"] == "generative-ai-chat"
    assert p["location"] == "compartment"
    assert p["compartment"] == "ai"
    assert p["condition"] is None


def test_parse_handles_case_ids_and_where(lab):
    p = lab.parse_statement(
        "Allow group id ocid1.group.oc1..x to READ objects\n"
        "  in compartment id ocid1.compartment.oc1..y "
        "where target.bucket.name = 'docs'")
    assert p["subject_type"] == "group"
    assert p["subject"] == "ocid1.group.oc1..x"
    assert p["verb"] == "read"
    assert p["compartment"] == "ocid1.compartment.oc1..y"
    assert p["condition"] == "target.bucket.name = 'docs'"


def test_parse_tenancy_and_domain_subject(lab):
    p = lab.parse_statement(
        "allow dynamic-group 'Default'/'app-dg' to use keys in tenancy")
    assert p["subject"] == "Default/app-dg"
    assert p["location"] == "tenancy"
    assert p["compartment"] is None


def test_parse_rejects_nonsense(lab):
    assert lab.parse_statement("please let the app read things") is None


def test_least_privilege_policy_is_clean(lab):
    good = [
        "allow dynamic-group app-dg to use generative-ai-family "
        "in compartment ai",
        "allow dynamic-group app-dg to read objects in compartment ai "
        "where target.bucket.name = 'rag-docs'",
        "allow service objectstorage-ap-singapore-1 to use keys "
        "in tenancy where target.key.id = 'ocid1.key.oc1..k'",
    ]
    assert lab.check_policies(good) == []


def test_manage_all_resources_in_tenancy(lab):
    found = lab.check_policies(
        ["allow group admins to manage all-resources in tenancy"])
    assert rules(found) == ["MANAGE_ALL_IN_TENANCY"]


def test_any_user_without_condition(lab):
    found = lab.check_policies(
        ["allow any-user to use generative-ai-chat in compartment ai"])
    assert rules(found) == ["ANY_USER_NO_CONDITION"]


def test_any_user_with_condition_is_allowed(lab):
    found = lab.check_policies([
        "allow any-user to use generative-ai-chat in compartment ai "
        "where any {request.principal.type='genaiagent'}"])
    assert found == []


def test_app_with_manage_on_genai(lab):
    found = lab.check_policies([
        "allow dynamic-group app-dg to manage generative-ai-family "
        "in compartment ai"])
    assert rules(found) == ["APP_MANAGES_GENAI"]


def test_people_may_manage_genai_in_a_compartment(lab):
    found = lab.check_policies([
        "allow group ai-admins to manage generative-ai-family "
        "in compartment ai"])
    assert found == []


def test_tenancy_scope_for_an_app(lab):
    found = lab.check_policies([
        "allow dynamic-group app-dg to use generative-ai-chat in tenancy"])
    assert rules(found) == ["TENANCY_SCOPE"]
    assert found[0]["severity"] == "medium"


def test_unparseable_statement(lab):
    found = lab.check_policies(["give everyone access"])
    assert rules(found) == ["PARSE_ERROR"]


def test_high_findings_come_first(lab):
    found = lab.check_policies([
        "allow dynamic-group app-dg to use generative-ai-chat in tenancy",
        "allow group admins to manage all-resources in tenancy",
    ])
    assert rules(found) == ["MANAGE_ALL_IN_TENANCY", "TENANCY_SCOPE"]


def test_example_run_matches_expected_output(lab, capsys):
    lab.main()
    out = capsys.readouterr().out
    expected = (Path(__file__).parent / "expected_output.txt").read_text()
    assert out == expected
