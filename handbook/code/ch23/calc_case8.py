"""Case 8: service agents at a furniture retailer. Inputs are invented."""
from stats_tools import wilson
MIX = {"order": (0.40, 2.5), "product": (0.30, 4.6),
       "returns": (0.18, 3.0), "other": (0.12, 2.7)}


def results() -> dict[str, float]:
    contacts = 9_000
    search = sum(share * minutes for share, minutes in MIX.values())
    order = contacts * 0.40 * 1.5 / 60
    product = contacts * 0.30 * 2.0 / 60
    used = order * 0.6
    low, high = wilson(18, 60)
    return {
        "product_share_low": low, "product_share_high": high,
        "order_contacts": contacts * 0.40,
        "mix_sum": sum(s for s, _ in MIX.values()),
        "search_minutes": search,
        "share_of_contact": search / 8.5,
        "search_hours_day": contacts * search / 60,
        "order_hours_day": order, "product_hours_day": product,
        "order_hours_used": used, "hours_year": used * 250,
        "money_year": used * 250 * 32,
    }


if __name__ == "__main__":
    for name, value in results().items():
        print(f"{name}: {value:,.3f}")
