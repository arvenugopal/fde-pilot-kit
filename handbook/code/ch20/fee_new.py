"""Step 2: countries and customer levels are data."""
from dataclasses import dataclass


# [region new]
@dataclass(frozen=True)
class Zone:
    extra: int                    # cents on top of the parcel price
    freight: int                  # price for more than 30 kg
    express: bool
    free_factor: int = 1          # multiplies the free-delivery limit

@dataclass(frozen=True)
class Tier:
    free_from: int                # order total for free delivery
    discount: int = 0
    free_express: bool = False

ZONES = {"DE": Zone(0, 4900, express=True),
         "AT": Zone(500, 6900, express=False),
         "CH": Zone(990, 8900, express=False, free_factor=2)}       # new
STANDARD = Tier(free_from=10000)
TIERS = {"gold": Tier(5000, discount=100),
         "platinum": Tier(5000, discount=100, free_express=True)}   # new

def fee(order: dict, customer: dict) -> int:
    """Delivery fee in cents, or -1 if we cannot deliver."""
    zone = ZONES.get(order["country"])
    if zone is None or not order["kg"] > 0:
        return -1
    if not order["kg"] <= 30:
        return zone.freight       # express is ignored. Old rule: ask!
    if order["express"] and not zone.express:
        return -1
    tier = TIERS.get(customer["tier"], STANDARD)
    price = (490 if order["kg"] <= 5 else 990) + zone.extra
    if order["express"]:
        price *= 2
    if not order["total"] >= tier.free_from * zone.free_factor:
        return price - tier.discount
    if order["express"] and not tier.free_express:
        return price
    return 0
# [end new]
