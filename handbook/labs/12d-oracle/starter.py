"""Lab 12d: Oracle (OCI) track checks (your exercise).

Three small tools an FDE uses before an OCI Generative AI pilot:
  estimate_monthly_cost  characters (on-demand) + unit-hours (dedicated)
  parse_statement        split one OCI policy statement into its parts
  check_policies         find risky OCI IAM policy statements

On-demand OCI Generative AI is billed by characters, not tokens:
one character is one transaction, priced per 10,000 transactions.
All prices in this file are EXAMPLE numbers, not real OCI prices.

Run: python3 handbook/labs/12d-oracle/solution.py
"""

import re

# [region cost]
def estimate_monthly_cost(requests_per_day, prompt_chars, response_chars,
                          price_per_10k_chars, embed_chars_per_month=0,
                          embed_price_per_10k_chars=0.0, cluster_units=0.0,
                          cluster_replicas=0, unit_hour_price=0.0,
                          days=30):
    """Return the monthly cost in parts, rounded to cents.

    On-demand chat: (prompt + response characters) / 10,000 x price.
    Dedicated AI cluster: hours x replicas x AI units x unit-hour price.
    A dedicated cluster costs the same whether it is busy or idle.
    """
    # TODO: chars = requests_per_day * days * (prompt + response).
    # On-demand = chars / 10,000 * price. Embeddings the same way.
    # Dedicated = days * 24 * replicas * units * unit_hour_price.
    # Round each part to cents, then add "total".
    raise NotImplementedError(
        "estimate_monthly_cost: see the TODO above")
# [end cost]


# [region parse]
STATEMENT = re.compile(
    r"^allow\s+(?P<subject>.+?)\s+to\s+"
    r"(?:(?P<verb>inspect|read|use|manage)\s+(?P<resource>[\w-]+)"
    r"|(?P<perms>\{[^}]*\}))"
    r"\s+in\s+(?P<location>tenancy|compartment\s+id\s+\S+"
    r"|compartment\s+\S+)"
    r"(?:\s+where\s+(?P<condition>.+))?$",
    re.IGNORECASE)


def parse_statement(text):
    """Return a dict with subject_type, subject, verb, resource,
    location ("tenancy" or "compartment"), compartment, condition.
    Return None when the statement does not match the syntax."""
    # TODO: collapse spaces, match STATEMENT, then fill the dict.
    # The subject's first word is its type. Drop a leading "id " and
    # quotes from the name. location is "tenancy" or "compartment".
    raise NotImplementedError(
        "parse_statement: see the TODO above")
# [end parse]


# [region policies]
APP_SUBJECTS = ("dynamic-group", "any-user", "any-group")


def check_policies(statements):
    """Return findings (dicts with rule, severity, text) for a list of
    OCI policy statements. Sorted: high first, then by statement order."""
    # TODO: parse each statement (number them from 1). Rules:
    #   PARSE_ERROR (medium), MANAGE_ALL_IN_TENANCY (high),
    #   ANY_USER_NO_CONDITION (high), APP_MANAGES_GENAI (high),
    #   TENANCY_SCOPE (medium, not for service, not if manage-all).
    # Sort high first; keep statement order inside a severity.
    raise NotImplementedError(
        "check_policies: see the TODO above")
# [end policies]


# Invented policy of an invented bank pilot.
EXAMPLE_POLICY = [
    "allow dynamic-group app-dg to use generative-ai-family "
    "in compartment ai",
    "allow dynamic-group app-dg to manage generative-ai-family "
    "in tenancy",
    "allow any-user to use generative-ai-chat in compartment ai",
    "allow group vendor-admins to manage all-resources in tenancy",
    "allow service objectstorage-ap-singapore-1 to use keys "
    "in compartment ai where target.key.id = 'ocid1.key.oc1..example'",
    "let the app read buckets please",
]


def main():
    cost = estimate_monthly_cost(
        requests_per_day=2_000, prompt_chars=12_000, response_chars=1_600,
        price_per_10k_chars=0.02)
    print("Example monthly cost, on-demand (example prices, USD):")
    for k, v in cost.items():
        print(f"  {k:10} {v:10.2f}")
    cluster = estimate_monthly_cost(
        0, 0, 0, 0.0, cluster_units=24.04, cluster_replicas=1,
        unit_hour_price=1.00)
    print("Example dedicated cluster, 1 replica of 24.04 units:")
    print(f"  {'dedicated':10} {cluster['dedicated']:10.2f}")
    print()
    print("Policy findings:")
    findings = check_policies(EXAMPLE_POLICY)
    for f in findings:
        print(f"  [{f['severity']}] {f['rule']}")
        print(f"      {f['text']}")
    print(f"{len(findings)} findings")


if __name__ == "__main__":
    main()
