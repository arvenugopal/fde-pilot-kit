import random

from alg_cheapest_route import cheapest_route


def test_examples():
    # [region tests]
    legs = [("Dresden", "Berlin", 40), ("Berlin", "Hamburg", 50),
            ("Hamburg", "Oslo", 60), ("Berlin", "Oslo", 190),
            ("Dresden", "Oslo", 300)]
    assert cheapest_route(legs, "Dresden", "Oslo", max_changes=0) == 300
    assert cheapest_route(legs, "Dresden", "Oslo", max_changes=1) == 230
    assert cheapest_route(legs, "Dresden", "Oslo", max_changes=2) == 150
    assert cheapest_route(legs, "Oslo", "Dresden", max_changes=9) is None
    # [end tests]
    assert cheapest_route(legs, "Oslo", "Oslo", max_changes=0) == 0


def test_random():
    for seed in range(800):
        rng = random.Random(seed)
        legs = [(rng.choice("abcde"), rng.choice("abcde"), rng.randint(0, 9))
                for _ in range(rng.randint(0, 9))]
        changes = rng.randint(0, 3)
        start, goal = rng.choice("abcde"), rng.choice("abcde")
        prices = []

        def walk(place, price, used):    # slow: try every way
            if place == goal:
                prices.append(price)
            if used <= changes:
                for a, b, extra in legs:
                    if a == place:
                        walk(b, price + extra, used + 1)
        walk(start, 0, 0)
        assert cheapest_route(legs, start, goal, changes) == min(
            prices, default=None), seed
