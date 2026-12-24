"""Lab 24a: numbers and checks for a four-cloud design (your exercise).

  capacity          users and tokens -> requests per second, tokens/minute
  pick_services     cloud + needs -> service names from services.yaml
  residency_check   design + allowed regions -> list of findings

Fill in the TODO functions, then run:
  python3 -m pytest handbook/labs/24a-cloud-design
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
    # TODO: active = users * peak_share; requests per hour =
    # active * questions; divide by 3600; tokens per minute =
    # rps * 60 * tokens. Return the six keys rounded like the tests.
    raise NotImplementedError("TODO: rps = active * q / 3600")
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
    # TODO: load the table if None; ValueError for an unknown
    # cloud; map each need to row.get(need, "not in table").
    raise NotImplementedError("TODO: look up each need in the table")
# [end pick]


# [region residency]
def residency_check(design, allowed_regions):
    """Findings for components that may put data outside allowed regions.

    A component is a dict with name, region, routing and, if it stores
    data, stores_data and backup_region. Returns sorted strings.
    """
    # TODO: for each component check: region given, region
    # allowed, routing is in-region, backup region allowed.
    raise NotImplementedError("TODO: one finding string per problem")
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
