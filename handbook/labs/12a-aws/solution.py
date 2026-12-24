"""AWS track lab: Bedrock cost and IAM policy checks (worked answer).

    python3 handbook/labs/12a-aws/solution.py

The bank, the traffic and the prices in this file are invented examples.
They are not AWS prices. Check the Amazon Bedrock pricing page for real ones.
"""
import json
from collections import namedtuple

Finding = namedtuple("Finding", "code statement message")


# [region arn]
def foundation_model_arn(region, model_id):
    """ARN of a Bedrock foundation model in one Region.

    Foundation models belong to AWS, so the account part is empty (::).
    """
    if not region or not model_id:
        raise ValueError("region and model_id are required")
    if model_id.startswith(("global.", "apac.", "us.", "eu.")):
        raise ValueError("that is an inference profile ID, not a model ID")
    return f"arn:aws:bedrock:{region}::foundation-model/{model_id}"
# [end arn]


# [region cost]
def estimate_monthly_cost(requests_per_day, in_tokens, out_tokens,
                          price_in_per_m, price_out_per_m, days=30):
    """Token cost for one month, in the currency of the prices.

    in_tokens and out_tokens are averages per request.
    Prices are per one million tokens.
    """
    values = (requests_per_day, in_tokens, out_tokens,
              price_in_per_m, price_out_per_m, days)
    if any(v < 0 for v in values):
        raise ValueError("inputs must not be negative")
    per_request = (in_tokens * price_in_per_m
                   + out_tokens * price_out_per_m) / 1_000_000
    return round(per_request * requests_per_day * days, 2)
# [end cost]


# [region policy]
def _as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _has_source_vpce(condition):
    for operator_block in (condition or {}).values():
        for key in operator_block:
            if key.lower() == "aws:sourcevpce":
                return True
    return False


def check_policy(policy_json):
    """Return findings for an IAM policy that calls Bedrock models."""
    policy = (json.loads(policy_json) if isinstance(policy_json, str)
              else policy_json)
    findings = []
    for i, st in enumerate(_as_list(policy.get("Statement"))):
        if st.get("Effect") != "Allow":
            continue
        name = st.get("Sid", str(i))
        actions = [a.lower() for a in _as_list(st.get("Action"))]
        resources = _as_list(st.get("Resource"))
        if "*" in actions:
            findings.append(Finding("action-star", name,
                                    "Action '*' allows every AWS action"))
        if "bedrock:*" in actions:
            findings.append(Finding("bedrock-star", name,
                                    "bedrock:* allows every Bedrock action"))
        if "*" in resources:
            findings.append(Finding("resource-star", name,
                                    "Resource '*' allows every model"))
        calls_model = any(a == "*" or a.startswith("bedrock:invoke")
                          or a == "bedrock:*" for a in actions)
        if calls_model and not _has_source_vpce(st.get("Condition")):
            findings.append(Finding("no-source-vpce", name,
                                    "no aws:SourceVpce condition"))
    return findings
# [end policy]


# [region main]
def main():
    # Invented: a bank help desk bot, 4,000 questions a day.
    # Example prices only, not real ones: 2.00 in, 10.00 out per 1M.
    cost = estimate_monthly_cost(4000, 3000, 400, 2.00, 10.00)
    print(f"Example monthly token cost: {cost:,.2f}")
    no_rag = estimate_monthly_cost(4000, 600, 400, 2.00, 10.00)
    print(f"Same bot with 600 input tokens: {no_rag:,.2f}")

    arn = foundation_model_arn("ap-southeast-1", "anthropic.claude-sonnet-5")
    print("Model ARN:")
    print(" ", arn)

    loose = {"Statement": [{"Effect": "Allow", "Action": "bedrock:*",
                            "Resource": "*"}]}
    tight = {"Statement": [{
        "Sid": "InvokeOneModel", "Effect": "Allow",
        "Action": "bedrock:InvokeModel", "Resource": arn,
        "Condition": {"StringEquals": {"aws:SourceVpce": "vpce-0example"}},
    }]}
    for label, policy in (("loose", loose), ("tight", tight)):
        found = check_policy(json.dumps(policy))
        print(f"{label} policy: {len(found)} finding(s)")
        for f in found:
            print(f"  [{f.code}] statement {f.statement}: {f.message}")
# [end main]


if __name__ == "__main__":
    main()
