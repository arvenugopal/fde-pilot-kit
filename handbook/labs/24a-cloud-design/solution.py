"""Lab 24a: numbers and checks for a four-cloud design (worked answer).

  capacity          users and tokens -> requests per second, tokens/minute
  pick_services     cloud + needs -> service names from services.yaml
  residency_check   design + allowed regions -> list of findings

Run: python3 handbook/labs/24a-cloud-design/solution.py
"""

from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
SINGAPORE = {"ap-southeast-1", "asia-southeast1", "southeastasia",
             "ap-singapore-1", "ap-singapore-2"}


# [region capacity]
def capacity(users, peak_share, questions_per_hour, tokens_in, tokens_out):
    """Peak load for a chat assistant.

    users: staff who may use it; peak_share: share active in the busiest
    hour (0.2 = 20%); questions_per_hour: per active user; tokens_in and
    tokens_out: per question (prompt with passages, and the answer).
    """
    active = users * peak_share
    per_hour = active * questions_per_hour
    rps = per_hour / 3600
    tpm_in = rps * 60 * tokens_in
    tpm_out = rps * 60 * tokens_out
    return {
        "active_users": round(active),
        "requests_per_hour": round(per_hour),
        "requests_per_second": round(rps, 2),
        "tokens_per_minute_in": round(tpm_in),
        "tokens_per_minute_out": round(tpm_out),
        "tokens_per_minute": round(tpm_in + tpm_out),
    }
# [end capacity]


def load_yaml(name):
    with open(HERE / name, encoding="utf-8") as f:
        return yaml.safe_load(f)


# [region pick]
def pick_services(cloud, needs, table=None):
    """Return {need: service} for one cloud. Unknown cloud: ValueError.

    A need that the table does not know maps to "not in table", so the
    gap shows up in the review instead of silently disappearing.
    """
    table = table or load_yaml("services.yaml")["services"]
    if cloud not in table:
        raise ValueError(f"unknown cloud {cloud!r}; use one of "
                         f"{sorted(table)}")
    row = table[cloud]
    return {need: row.get(need, "not in table") for need in needs}
# [end pick]


# [region residency]
def residency_check(design, allowed_regions):
    """Findings for components that may put data outside allowed regions.

    A component is a dict with name, region, routing and, if it stores
    data, stores_data and backup_region. Returns sorted strings.
    """
    allowed = set(allowed_regions)
    findings = []
    for c in design["components"]:
        name = c["name"]
        region = c.get("region")
        if not region:
            findings.append(f"{name}: no region given")
            continue
        if region not in allowed:
            findings.append(f"{name}: region {region} not allowed")
        routing = c.get("routing", "in-region")
        if routing != "in-region":
            findings.append(f"{name}: {routing} routing may leave "
                            "the allowed regions")
        if c.get("stores_data"):
            backup = c.get("backup_region")
            if backup not in allowed:
                findings.append(f"{name}: backup in {backup} not allowed")
    return sorted(findings)
# [end residency]


def main():
    load = capacity(20_000, 0.2, 4, 3_000, 300)
    print("1. Capacity for 20,000 staff (invented numbers)")
    for k, v in load.items():
        print(f"   {k:<22} {v:,}")

    print("2. Services per cloud")
    needs = ["model", "vector_store", "guardrails"]
    for cloud in ["aws", "gcp", "azure", "oracle"]:
        print(f"   {cloud}")
        for need, svc in pick_services(cloud, needs).items():
            print(f"     {need:<13} {svc}")

    print("3. Residency check (allowed: Singapore regions only)")
    for name, design in load_yaml("designs.yaml")["designs"].items():
        found = residency_check(design, SINGAPORE)
        print(f"   {name}: {len(found)} finding(s)")
        for f in found:
            print(f"     - {f}")


if __name__ == "__main__":
    main()
