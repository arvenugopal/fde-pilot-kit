"""Case 7: how one late start moves through a day of flights."""

# US shares of all flights, October 2026, as shown by BTS (percent).
BTS = {"late_aircraft": 8.12, "carrier": 6.14, "nas": 4.84,
       "weather": 0.37, "security": 0.04}


# [region chain]
def delay_chain(first_delay: int, buffers: list[int]) -> list[int]:
    """Delay of each flight that one aircraft makes in a day.

    buffers[i] = spare minutes on the ground before flight i + 2.
    """
    if first_delay < 0 or any(b < 0 for b in buffers):
        raise ValueError("minutes must not be negative")
    delays = [first_delay]
    for spare in buffers:
        delays.append(max(0, delays[-1] - spare))
    return delays
# [end chain]


def results() -> dict[str, float]:
    late = sum(BTS.values())
    forty = delay_chain(40, [10] * 4)
    thirty = delay_chain(30, [10] * 4)
    return {
        "bts_late": late,
        "bts_late_aircraft_share": BTS["late_aircraft"] / late,
        "chain40": sum(forty), "chain30": sum(thirty),
        "saved": sum(forty) - sum(thirty),
        "factor": sum(forty) / 40,
        "late15_40": sum(d >= 15 for d in forty),
        "late15_30": sum(d >= 15 for d in thirty),
        "flights_day": 100 * 5,
    }


if __name__ == "__main__":
    print("first flight 40 min late:", delay_chain(40, [10] * 4))
    print("first flight 30 min late:", delay_chain(30, [10] * 4))
    for name, value in results().items():
        print(f"{name}: {value:,.3f}")
