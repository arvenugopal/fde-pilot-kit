"""GCP track lab: Vertex AI cost and IAM binding checks (worked answer).

    python3 handbook/labs/12b-gcp/solution.py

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
    parts = (project, location, key_ring, key)
    if not all(parts):
        raise ValueError("project, location, key_ring and key are required")
    if location == "global":
        raise ValueError("a CMEK key must be in the same region as the data")
    return (f"projects/{project}/locations/{location}/"
            f"keyRings/{key_ring}/cryptoKeys/{key}")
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
    values = (requests_per_day, in_tokens, out_tokens,
              price_in_per_m, price_out_per_m, days)
    if any(v < 0 for v in values):
        raise ValueError("inputs must not be negative")
    if in_tokens > long_context_over and long_price_in_per_m is not None:
        price_in_per_m = long_price_in_per_m
        if long_price_out_per_m is not None:
            price_out_per_m = long_price_out_per_m
    per_request = (in_tokens * price_in_per_m
                   + out_tokens * price_out_per_m) / 1_000_000
    return round(per_request * requests_per_day * days, 2)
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
    findings = []
    for b in bindings:
        role = b.get("role", "")
        for member in b.get("members", []):
            if role in BASIC_ROLES:
                findings.append(Finding(BASIC_ROLES[role], role, member,
                                        "basic role: far too broad"))
            if member in PUBLIC:
                findings.append(Finding(PUBLIC[member], role, member,
                                        "anyone on the internet"))
            if (role == "roles/aiplatform.admin"
                    and member.startswith("serviceAccount:")
                    and not _is_service_agent(member)):
                findings.append(Finding("app-sa-ai-admin", role, member,
                                        "app needs aiplatform.user only"))
    return findings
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
