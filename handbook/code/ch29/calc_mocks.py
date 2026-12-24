"""Check every number that is used in the mock interviews."""
import math

# --- Mock 3: lift repair -------------------------------------------------
visits = 26_000
second = round(visits * 0.29)
part_missing = round(second * 0.45)
saved_visits = round(part_missing * 0.30)
tokens_in, tokens_out = 8 * 7_000, 8 * 400
model_cost = (tokens_in * 2 + tokens_out * 10) / 1_000_000
MOCK3 = {
    "second visits": second,
    "because of the part": part_missing,
    "cost of these, euros a month": part_missing * 240,
    "avoided at 30%": saved_visits,
    "saved euros a month": saved_visits * 240,
    "model dollars per visit": round(model_cost, 3),
    "model dollars a month": round(model_cost * visits),
}

# --- Mock 4: water losses ------------------------------------------------
fed, billed = 60_000, 46_800
lost = fed - billed
leaks_lost, meters, unbilled = 9_000, 2_700, 1_500
new_per_day, run_days, flow = 3.75, 60, 40
open_leaks = new_per_day * run_days            # Little's law
half = new_per_day / 2                         # metered zones
saved_days = 38 - 5
saved_water = half * saved_days * flow
MOCK4 = {
    "lost": lost,
    "lost share": round(lost / fed, 3),
    "parts add up": leaks_lost + meters + unbilled == lost,
    "open leaks": open_leaks,
    "leak water": open_leaks * flow,
    "days add up": 38 + 9 + 13 == run_days,
    "new leaks a week": new_per_day * 7,
    "leak cost a year": round(leaks_lost * 0.60 * 365),
    "work days for one round": 120 / 2,
    "mean wait, calendar days": 60 / 5 * 7 / 2,
    "saved water a day": saved_water,
    "new lost share": round((lost - saved_water) / fed, 3),
    "saved euros a year": round(saved_water * 0.60 * 365),
    "backlog of leaks to repair once": half * saved_days,
    "1 m3 per hour per day": 24,
}


# A list does not search: how many crews does the plan need?
def zone_checks(listed: int) -> tuple[float, float]:
    """Checks per week for the list and for the old round."""
    for_list = new_per_day * 7 / 2 * listed / 40   # one check per leak
    old_round = (120 - listed) / 12                # once in 12 weeks
    return for_list, old_round


def crews(listed: int) -> int:
    return math.ceil(sum(zone_checks(listed)) / 5)  # five days a week


crew_cost = 180_000
MOCK4_CREWS = {
    "checks a week, two crews": 2 * 5,
    "weeks for one round": 120 / (2 * 5),
    "test, 20 zones: list, round": zone_checks(20),
    "test: together, crews": (sum(zone_checks(20)), crews(20)),
    "full, 40 zones: list, round": zone_checks(40),
    "full: together, crews": (sum(zone_checks(40)), crews(40)),
    "cost of more crews a year": (crews(40) - 2) * crew_cost,
    "left a year": round(saved_water * 0.60 * 365)
    - (crews(40) - 2) * crew_cost,
    # the other 80 zones also get half of the new leaks
    "days longer there that eat the gain": saved_water / (half * flow),
}

# --- Mock 5: invoices ----------------------------------------------------
invoices, by_hand, check = 5_200, 9, 1
before = invoices * by_hand / 60
mean_now = 0.62 * check + 0.38 * by_hand
now = invoices * mean_now / 60
MOCK5 = {
    "hours before": before,
    "minutes now": round(mean_now, 2),
    "hours now": round(now),
    "saved hours": round(before - now),
    "test share right": 291 / 300,
    "ten times, manual share hours": round(52_000 * mean_now / 60),
}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = k / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half_width = (z / (1 + z * z / n)
                  * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5))
    return round(mid - half_width, 3), round(mid + half_width, 3)


if __name__ == "__main__":
    for name, table in (("3", MOCK3), ("4", MOCK4), ("4, crews", MOCK4_CREWS),
                        ("5", MOCK5)):
        print("Mock", name)
        for key, value in table.items():
            print(f"  {key:<34}{value}")
    print("wilson 291/300", wilson(291, 300))
    print("model budget 45 of 300 and 0 of 50:", wilson(45, 300), 3 / 50)
