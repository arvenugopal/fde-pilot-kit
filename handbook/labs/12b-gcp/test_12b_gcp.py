"""Tests for the GCP track lab. Prices and IDs are invented examples."""
import pytest

APP = "serviceAccount:kb-app@sgbank-ai-dev.iam.gserviceaccount.com"
AGENT = "serviceAccount:service-1@gcp-sa-aiplatform.iam.gserviceaccount.com"


def codes(findings):
    return sorted(f.code for f in findings)


def test_key_name(lab):
    name = lab.kms_key_name("p1", "asia-southeast1", "ring", "docs")
    assert name == ("projects/p1/locations/asia-southeast1/"
                    "keyRings/ring/cryptoKeys/docs")


def test_key_name_refuses_global_and_empty(lab):
    with pytest.raises(ValueError):
        lab.kms_key_name("p1", "global", "ring", "docs")
    with pytest.raises(ValueError):
        lab.kms_key_name("p1", "asia-southeast1", "", "docs")


def test_cost_simple_numbers(lab):
    assert lab.estimate_monthly_cost(1000, 1000, 0, 1.00, 5.00) == 30.00
    assert lab.estimate_monthly_cost(1000, 0, 100, 1.00, 5.00) == 15.00


def test_long_context_price_applies_to_whole_request(lab):
    # 250k input tokens is over 200k: input AND output use long prices.
    cost = lab.estimate_monthly_cost(1, 250_000, 1000, 1.0, 8.0,
                                     2.0, 12.0, days=1)
    assert cost == round((250_000 * 2.0 + 1000 * 12.0) / 1e6, 2)


def test_exactly_at_the_limit_is_normal_price(lab):
    cost = lab.estimate_monthly_cost(1, 200_000, 0, 1.0, 8.0, 2.0, 12.0,
                                     days=1)
    assert cost == 0.2


def test_no_long_price_given_keeps_normal_price(lab):
    assert lab.estimate_monthly_cost(1, 300_000, 0, 1.0, 8.0,
                                     days=1) == 0.3


def test_cost_refuses_negative(lab):
    with pytest.raises(ValueError):
        lab.estimate_monthly_cost(10, -5, 0, 1.0, 1.0)


def test_basic_and_public_roles(lab):
    found = lab.check_iam_bindings([
        {"role": "roles/owner", "members": ["user:ana@example.com"]},
        {"role": "roles/editor", "members": [APP]},
        {"role": "roles/storage.objectViewer",
         "members": ["allUsers", "allAuthenticatedUsers"]},
    ])
    assert codes(found) == ["basic-role-editor", "basic-role-owner",
                            "public-allauthenticated", "public-allusers"]


def test_ai_admin_on_app_account_only(lab):
    found = lab.check_iam_bindings([
        {"role": "roles/aiplatform.admin",
         "members": [APP, AGENT, "group:ml-admins@example.com"]},
    ])
    assert [(f.code, f.member) for f in found] == [("app-sa-ai-admin", APP)]


def test_clean_bindings(lab):
    found = lab.check_iam_bindings([
        {"role": "roles/aiplatform.user", "members": [APP]},
        {"role": "roles/run.invoker",
         "members": ["group:pilot-users@example.com"]},
    ])
    assert found == []
