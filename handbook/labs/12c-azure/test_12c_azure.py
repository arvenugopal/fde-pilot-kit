"""Tests for lab 12c (Azure track). No network, no Azure account.

    python3 -m pytest handbook/labs/12c-azure
    LAB=solution python3 -m pytest handbook/labs/12c-azure
"""

import pytest

SUB = "/subscriptions/00000000-0000-0000-0000-000000000000"
RG = SUB + "/resourceGroups/rg-aiassist"
ACCOUNT = RG + "/providers/Microsoft.CognitiveServices/accounts/ais-x"


def rules(findings):
    return [f["rule"] for f in findings]


def test_scope_level(lab):
    assert lab.scope_level(SUB) == "subscription"
    assert lab.scope_level(RG) == "resource_group"
    assert lab.scope_level(ACCOUNT) == "resource"


def test_cost_parts_and_total(lab):
    cost = lab.estimate_monthly_cost(
        requests_per_day=1_000, input_tokens=1_000, output_tokens=500,
        price_in_per_million=1.0, price_out_per_million=4.0)
    # 30,000 requests: 30M input tokens x 1 + 15M output tokens x 4
    assert cost["model"] == 90.0
    assert cost["search"] == 0.0
    assert cost["total"] == 90.0


def test_search_is_paid_per_hour_even_when_idle(lab):
    cost = lab.estimate_monthly_cost(
        requests_per_day=0, input_tokens=0, output_tokens=0,
        price_in_per_million=1.0, price_out_per_million=1.0,
        search_units=2, search_unit_hour_price=0.5)
    assert cost["model"] == 0.0
    assert cost["search"] == 730.0


def test_logs_are_added(lab):
    cost = lab.estimate_monthly_cost(
        10, 100, 10, 1.0, 1.0, log_gb_per_month=5, log_price_per_gb=2.5)
    assert cost["logs"] == 12.5
    assert cost["total"] == round(cost["model"] + 12.5, 2)


def test_negative_counts_are_rejected(lab):
    with pytest.raises(ValueError):
        lab.estimate_monthly_cost(-1, 100, 10, 1.0, 1.0)


def test_clean_setup_has_no_findings(lab):
    good = [{"principal": "id-app", "principal_type": "ManagedIdentity",
             "role": "Cognitive Services OpenAI User", "scope": ACCOUNT,
             "for_app": True}]
    assert lab.check_role_assignments(good) == []


def test_owner_on_subscription_is_flagged(lab):
    a = [{"principal": "ops", "principal_type": "Group", "role": "Owner",
          "scope": SUB, "for_app": False}]
    assert rules(lab.check_role_assignments(a)) == [
        "BROAD_ROLE_AT_SUBSCRIPTION"]


def test_contributor_on_resource_group_is_not_this_rule(lab):
    a = [{"principal": "ops", "principal_type": "Group",
          "role": "Contributor", "scope": RG, "for_app": False}]
    assert lab.check_role_assignments(a) == []


def test_app_using_a_person_is_flagged(lab):
    a = [{"principal": "dev@example.com", "principal_type": "User",
          "role": "Cognitive Services OpenAI User", "scope": ACCOUNT,
          "for_app": True}]
    assert rules(lab.check_role_assignments(a)) == ["APP_USES_PERSON"]


def test_ai_role_on_resource_group_is_too_wide(lab):
    a = [{"principal": "id-app", "principal_type": "ManagedIdentity",
          "role": "Cognitive Services User", "scope": RG,
          "for_app": True}]
    found = lab.check_role_assignments(a)
    assert rules(found) == ["AI_ROLE_TOO_WIDE"]
    assert found[0]["severity"] == "medium"


def test_key_auth_is_flagged_once(lab):
    found = lab.check_role_assignments([], local_auth_enabled=True)
    assert rules(found) == ["KEY_AUTH_ENABLED"]


def test_findings_are_sorted_high_first(lab):
    a = [{"principal": "dev@example.com", "principal_type": "User",
          "role": "Cognitive Services OpenAI User", "scope": RG,
          "for_app": True}]
    found = lab.check_role_assignments(a, local_auth_enabled=True)
    assert rules(found) == ["APP_USES_PERSON", "KEY_AUTH_ENABLED",
                            "AI_ROLE_TOO_WIDE"]


def test_example_run_matches_expected_output(lab, capsys):
    from pathlib import Path
    lab.main()
    out = capsys.readouterr().out
    expected = (Path(__file__).parent / "expected_output.txt").read_text()
    assert out == expected
