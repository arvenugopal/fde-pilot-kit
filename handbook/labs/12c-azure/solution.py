"""Lab 12c: Azure track checks (worked answer).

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
    if requests_per_day < 0 or input_tokens < 0 or output_tokens < 0:
        raise ValueError("counts must not be negative")
    requests = requests_per_day * days
    model = (requests * input_tokens / 1_000_000 * price_in_per_million
             + requests * output_tokens / 1_000_000 * price_out_per_million)
    search = search_units * search_unit_hour_price * HOURS_PER_MONTH
    logs = log_gb_per_month * log_price_per_gb
    parts = {"model": model, "search": search, "logs": logs}
    parts = {k: round(v, 2) for k, v in parts.items()}
    parts["total"] = round(sum(parts.values()), 2)
    return parts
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
    findings = []
    for a in assignments:
        who, role = a["principal"], a["role"]
        level = scope_level(a["scope"])
        if role in BROAD_ROLES and level == "subscription":
            findings.append({
                "rule": "BROAD_ROLE_AT_SUBSCRIPTION", "severity": "high",
                "text": f"{who} has {role} on the whole subscription"})
        if a.get("for_app") and a["principal_type"] not in APP_PRINCIPALS:
            findings.append({
                "rule": "APP_USES_PERSON", "severity": "high",
                "text": f"{who} is a {a['principal_type']}, "
                        "give the app a managed identity"})
        if role in AI_DATA_ROLES and level != "resource":
            findings.append({
                "rule": "AI_ROLE_TOO_WIDE", "severity": "medium",
                "text": f"{who} has it on a {level}, "
                        "use the AI account"})
    if local_auth_enabled:
        findings.append({
            "rule": "KEY_AUTH_ENABLED", "severity": "high",
            "text": "the AI account accepts keys, "
                    "set local_auth_enabled = false"})
    order = {"high": 0, "medium": 1}
    return sorted(findings, key=lambda f: (order[f["severity"]], f["rule"]))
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
