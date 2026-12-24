"""AWS track lab: Bedrock cost and IAM policy checks (your exercise).

    python3 -m pytest handbook/labs/12a-aws

Fill in the three TODO functions. The worked answer is in solution.py.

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
    # TODO: refuse empty values and inference profile IDs (global. apac.)
    raise NotImplementedError(
        "TODO foundation_model_arn: "
        "arn:aws:bedrock:REGION::foundation-model/ID")
# [end arn]


# [region cost]
def estimate_monthly_cost(requests_per_day, in_tokens, out_tokens,
                          price_in_per_m, price_out_per_m, days=30):
    """Token cost for one month, in the currency of the prices.

    in_tokens and out_tokens are averages per request.
    Prices are per one million tokens.
    """
    # TODO: per request = (in x price_in + out x price_out) / 1,000,000
    raise NotImplementedError(
        "TODO estimate_monthly_cost: "
        "tokens x price / 1M x requests x days")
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
    # TODO: loop over Allow statements; add a Finding for each problem:
    # action-star, bedrock-star, resource-star, no-source-vpce
    raise NotImplementedError(
        "TODO check_policy: "
        "flag *, bedrock:*, Resource * and no SourceVpce")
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
