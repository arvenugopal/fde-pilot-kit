"""Lab 12c: Azure track checks (your exercise).

Two small tools an FDE uses before a Microsoft Foundry pilot goes live:
  estimate_monthly_cost   tokens + search units + logs, per month
  check_role_assignments  find risky Azure role assignments and key auth

All prices in this file are EXAMPLE numbers, not real Azure prices.
Read the real ones on the pricing pages listed in the chapter.

Run: python3 handbook/labs/12c-azure/solution.py
"""

HOURS_PER_MONTH = 730  # Azure pricing pages use 730 hours for a month

# [region cost]
def estimate_monthly_cost(requests_per_day, input_tokens, output_tokens,
                          price_in_per_million, price_out_per_million,
                          search_units=1, search_unit_hour_price=0.0,
                          log_gb_per_month=0.0, log_price_per_gb=0.0,
                          days=30):
    """Return the monthly cost in parts, rounded to cents.

    Tokens are paid per million. A search unit is paid per hour,
    whether you use it or not. Logs are paid per GB.
    """
    # TODO: requests = requests_per_day * days. Model cost = requests *
    # tokens / 1,000,000 * price, for input and output. Search cost =
    # units * hour price * HOURS_PER_MONTH. Round each part, add "total".
    raise NotImplementedError(
        "estimate_monthly_cost: see the TODO above")
# [end cost]


BROAD_ROLES = {"Owner", "Contributor", "User Access Administrator"}
AI_DATA_ROLES = {
    "Cognitive Services OpenAI User",
    "Cognitive Services OpenAI Contributor",
    "Cognitive Services User",
    "Foundry User",
}
APP_PRINCIPALS = {"ServicePrincipal", "ManagedIdentity"}


def scope_level(scope):
    """Name the level of an Azure scope string.

    /subscriptions/x                      -> "subscription"
    /subscriptions/x/resourceGroups/y     -> "resource_group"
    anything longer                       -> "resource"
    """
    parts = [p for p in scope.strip().split("/") if p]
    if len(parts) <= 2:
        return "subscription"
    if len(parts) <= 4:
        return "resource_group"
    return "resource"


# [region roles]
def check_role_assignments(assignments, local_auth_enabled=False):
    """Return a list of findings, each a dict with rule, severity, text.

    Each assignment is a dict with: principal, principal_type
    ("User", "Group", "ServicePrincipal", "ManagedIdentity"),
    role, scope, and for_app (True when an app uses it).
    """
    # TODO: for each assignment, use scope_level(). Flag:
    #   BROAD_ROLE_AT_SUBSCRIPTION (high), APP_USES_PERSON (high),
    #   AI_ROLE_TOO_WIDE (medium). Then KEY_AUTH_ENABLED (high) once.
    # Sort by severity (high first), then by rule name.
    raise NotImplementedError(
        "check_role_assignments: see the TODO above")
# [end roles]


SUB = "/subscriptions/00000000-0000-0000-0000-000000000000"
ACCOUNT = (SUB + "/resourceGroups/rg-aiassist/providers/"
           "Microsoft.CognitiveServices/accounts/ais-aiassist")

# Invented assignments of an invented bank pilot.
EXAMPLE_ASSIGNMENTS = [
    {"principal": "id-aiassist", "principal_type": "ManagedIdentity",
     "role": "Cognitive Services OpenAI User", "scope": ACCOUNT,
     "for_app": True},
    {"principal": "dev.lim@example.com", "principal_type": "User",
     "role": "Cognitive Services OpenAI User",
     "scope": SUB + "/resourceGroups/rg-aiassist", "for_app": True},
    {"principal": "vendor-team", "principal_type": "Group",
     "role": "Contributor", "scope": SUB, "for_app": False},
]


def main():
    cost = estimate_monthly_cost(
        requests_per_day=2_000, input_tokens=3_000, output_tokens=400,
        price_in_per_million=2.00, price_out_per_million=8.00,
        search_units=1, search_unit_hour_price=0.34,
        log_gb_per_month=20, log_price_per_gb=3.00)
    print("Example monthly cost (example prices, USD):")
    for k, v in cost.items():
        print(f"  {k:7} {v:10.2f}")
    print()
    print("Findings:")
    findings = check_role_assignments(EXAMPLE_ASSIGNMENTS,
                                      local_auth_enabled=True)
    for f in findings:
        print(f"  [{f['severity']}] {f['rule']}")
        print(f"      {f['text']}")
    print(f"{len(findings)} findings")


if __name__ == "__main__":
    main()
