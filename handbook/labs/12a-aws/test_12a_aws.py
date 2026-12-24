"""Tests for the AWS track lab. Prices and IDs are invented examples."""
import json

import pytest

ARN = ("arn:aws:bedrock:ap-southeast-1::foundation-model/"
       "anthropic.claude-sonnet-5")


def codes(findings):
    return sorted(f.code for f in findings)


def test_model_arn_has_empty_account(lab):
    arn = lab.foundation_model_arn("ap-southeast-1",
                                   "anthropic.claude-sonnet-5")
    assert arn == ARN


def test_model_arn_refuses_profile_ids(lab):
    with pytest.raises(ValueError):
        lab.foundation_model_arn("ap-southeast-1",
                                 "global.anthropic.claude-sonnet-5")
    with pytest.raises(ValueError):
        lab.foundation_model_arn("", "anthropic.claude-sonnet-5")


def test_cost_simple_numbers(lab):
    # 1,000 requests a day, 1M input tokens a day at 1.00 = 1.00 a day.
    assert lab.estimate_monthly_cost(1000, 1000, 0, 1.00, 5.00) == 30.00
    # Output tokens: 1,000 x 100 = 100k a day at 5.00 per 1M = 0.50.
    assert lab.estimate_monthly_cost(1000, 0, 100, 1.00, 5.00) == 15.00


def test_cost_days_and_rounding(lab):
    assert lab.estimate_monthly_cost(10, 333, 0, 1.00, 0, days=1) == 0.0
    assert lab.estimate_monthly_cost(4000, 3000, 400, 2.0, 10.0) == 1200.0


def test_cost_refuses_negative(lab):
    with pytest.raises(ValueError):
        lab.estimate_monthly_cost(-1, 100, 100, 1.0, 1.0)


def test_loose_policy_gets_all_findings(lab):
    policy = {"Statement": [{"Effect": "Allow", "Action": "bedrock:*",
                             "Resource": "*"}]}
    found = lab.check_policy(json.dumps(policy))
    assert codes(found) == ["bedrock-star", "no-source-vpce",
                            "resource-star"]


def test_action_star_in_a_list(lab):
    policy = {"Statement": [{"Effect": "Allow", "Action": ["s3:Get*", "*"],
                             "Resource": [ARN]}]}
    assert "action-star" in codes(lab.check_policy(policy))


def test_tight_policy_is_clean(lab):
    policy = {"Statement": [{
        "Effect": "Allow", "Action": "bedrock:InvokeModel", "Resource": ARN,
        "Condition": {"StringEquals": {"aws:SourceVpce": "vpce-0abc"}}}]}
    assert lab.check_policy(json.dumps(policy)) == []


def test_deny_statements_are_ignored(lab):
    policy = {"Statement": [{"Effect": "Deny", "Action": "*",
                             "Resource": "*"}]}
    assert lab.check_policy(policy) == []


def test_finding_names_the_statement(lab):
    policy = {"Statement": [{"Sid": "Chat", "Effect": "Allow",
                             "Action": "bedrock:InvokeModel",
                             "Resource": ARN}]}
    found = lab.check_policy(policy)
    assert [(f.code, f.statement) for f in found] == [("no-source-vpce",
                                                       "Chat")]
