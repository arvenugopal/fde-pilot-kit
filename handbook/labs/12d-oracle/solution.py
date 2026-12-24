"""Lab 12d: Oracle (OCI) track checks (worked answer).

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
    if min(requests_per_day, prompt_chars, response_chars) < 0:
        raise ValueError("counts must not be negative")
    chars = requests_per_day * days * (prompt_chars + response_chars)
    on_demand = chars / 10_000 * price_per_10k_chars
    embeddings = embed_chars_per_month / 10_000 * embed_price_per_10k_chars
    hours = days * 24
    dedicated = hours * cluster_replicas * cluster_units * unit_hour_price
    parts = {"on_demand": on_demand, "embeddings": embeddings,
             "dedicated": dedicated}
    parts = {k: round(v, 2) for k, v in parts.items()}
    parts["total"] = round(sum(parts.values()), 2)
    return parts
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
    m = STATEMENT.match(" ".join(text.split()))
    if not m:
        return None
    subject = m.group("subject").strip()
    words = subject.split(None, 1)
    kind = words[0].lower()
    if kind in ("dynamic-group", "group", "service"):
        name = words[1] if len(words) > 1 else ""
        if name.lower().startswith("id "):
            name = name[3:]
        # 'Domain'/'name' form: keep "Domain/name" without quotes
        name = "/".join(x.strip("'\"") for x in name.split("/"))
    else:
        name = ""
    location = m.group("location")
    in_tenancy = location.lower() == "tenancy"
    return {
        "subject_type": kind,
        "subject": name,
        "verb": (m.group("verb") or "").lower() or None,
        "resource": (m.group("resource") or "").lower() or None,
        "permissions": m.group("perms"),
        "location": "tenancy" if in_tenancy else "compartment",
        "compartment": None if in_tenancy else location.split()[-1],
        "condition": m.group("condition"),
    }
# [end parse]


# [region policies]
APP_SUBJECTS = ("dynamic-group", "any-user", "any-group")


def check_policies(statements):
    """Return findings (dicts with rule, severity, text) for a list of
    OCI policy statements. Sorted: high first, then by statement order."""
    findings = []
    for n, text in enumerate(statements, start=1):
        p = parse_statement(text)
        if p is None:
            findings.append({"rule": "PARSE_ERROR", "severity": "medium",
                             "text": f"#{n} does not match the syntax"})
            continue
        manage_all = p["verb"] == "manage" and \
            p["resource"] == "all-resources"
        if manage_all and p["location"] == "tenancy":
            findings.append({"rule": "MANAGE_ALL_IN_TENANCY",
                             "severity": "high",
                             "text": f"#{n} gives full control of "
                                     "the whole tenancy"})
        if p["subject_type"] in ("any-user", "any-group") \
                and not p["condition"]:
            findings.append({"rule": "ANY_USER_NO_CONDITION",
                             "severity": "high",
                             "text": f"#{n} {p['subject_type']} with no "
                                     "where clause"})
        genai = (p["resource"] or "").startswith("generative-ai")
        if p["subject_type"] in APP_SUBJECTS and p["verb"] == "manage" \
                and genai:
            findings.append({"rule": "APP_MANAGES_GENAI",
                             "severity": "high",
                             "text": f"#{n} app identity can manage "
                                     f"{p['resource']}, use 'use'"})
        if p["location"] == "tenancy" and p["subject_type"] != "service" \
                and not (manage_all and p["location"] == "tenancy"):
            findings.append({"rule": "TENANCY_SCOPE", "severity": "medium",
                             "text": f"#{n} is for the whole tenancy, "
                                     "name a compartment"})
    order = {"high": 0, "medium": 1}
    return sorted(findings, key=lambda f: order[f["severity"]])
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
