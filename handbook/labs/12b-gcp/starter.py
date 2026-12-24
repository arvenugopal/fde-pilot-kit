"""GCP track lab: Vertex AI cost and IAM binding checks (your exercise).

    python3 -m pytest handbook/labs/12b-gcp

Fill in the three TODO functions. The worked answer is in solution.py.

The bank, the traffic and the prices in this file are invented examples.
They are not Google prices. Check the pricing page for real ones.
"""
from collections import namedtuple

Finding = namedtuple("Finding", "code role member message")

BASIC_ROLES = {"roles/owner": "basic-role-owner",
               "roles/editor": "basic-role-editor"}
PUBLIC = {"allUsers": "public-allusers",
          "allAuthenticatedUsers": "public-allauthenticated"}


# [region key]
def kms_key_name(project, location, key_ring, key):
    """Full resource name of a Cloud KMS key, as CMEK settings want it."""
    # TODO: refuse empty parts and "global"; then build the name
    raise NotImplementedError(
        "TODO kms_key_name: "
        "projects/P/locations/L/keyRings/R/cryptoKeys/K")
# [end key]


# [region cost]
def estimate_monthly_cost(requests_per_day, in_tokens, out_tokens,
                          price_in_per_m, price_out_per_m,
                          long_price_in_per_m=None,
                          long_price_out_per_m=None,
                          long_context_over=200_000, days=30):
    """Token cost for one month, in the currency of the prices.

    Some models have a second, higher price when a request has more than
    long_context_over input tokens. Then the whole request uses it.
    """
    # TODO: switch to the long prices when in_tokens > long_context_over
    raise NotImplementedError(
        "TODO estimate_monthly_cost: "
        "use the long prices above the threshold")
# [end cost]


# [region iam]
def _is_service_agent(member):
    # Google-managed service agents look like
    # serviceAccount:service-123@gcp-sa-aiplatform.iam.gserviceaccount.com
    return "@gcp-sa-" in member


def check_iam_bindings(bindings):
    """Return findings for the bindings of an IAM policy.

    bindings is a list like [{"role": "...", "members": ["..."]}].
    """
    # TODO: for each role and member, add a Finding for:
    # basic roles, allUsers / allAuthenticatedUsers, and
    # roles/aiplatform.admin on an app service account (not an agent)
    raise NotImplementedError(
        "TODO check_iam_bindings: "
        "flag owner, editor, public, ai admin")
# [end iam]


# [region main]
def main():
    # Invented: a bank help desk bot, 4,000 questions a day.
    # Example prices only, not real ones: 1.00 in, 8.00 out per 1M,
    # and 2.00 in, 12.00 out above 200k input tokens.
    normal = estimate_monthly_cost(4000, 3000, 400, 1.00, 8.00, 2.00, 12.00)
    print(f"Example monthly cost, 3k input tokens: {normal:,.2f}")
    huge = estimate_monthly_cost(40, 250_000, 400, 1.00, 8.00, 2.00, 12.00)
    print(f"40 whole-contract requests, 250k each: {huge:,.2f}")

    print("CMEK key:")
    print(" ", kms_key_name("sgbank-dev", "asia-southeast1", "kb", "docs"))

    app = "serviceAccount:kb-app@sgbank-ai-dev.iam.gserviceaccount.com"
    agent = ("serviceAccount:service-1@gcp-sa-aiplatform"
             ".iam.gserviceaccount.com")
    bindings = [
        {"role": "roles/editor", "members": [app]},
        {"role": "roles/aiplatform.admin", "members": [app, agent]},
        {"role": "roles/run.invoker", "members": ["allUsers"]},
        {"role": "roles/aiplatform.user", "members": [app]},
    ]
    found = check_iam_bindings(bindings)
    print(f"{len(found)} finding(s):")
    for f in found:
        print(f"  [{f.code}] {f.role}: {f.message}")
# [end main]


if __name__ == "__main__":
    main()
