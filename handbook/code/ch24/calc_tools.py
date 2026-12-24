"""Small helpers for the estimates in this chapter."""
DAY = 86_400


def per_second(per_day: float, peak: float = 1.0) -> float:
    return per_day / DAY * peak


def in_progress(per_sec: float, seconds: float) -> float:
    """Little's law: items in progress = arrival rate x time per item."""
    return per_sec * seconds


def cost(tok_in: float, tok_out: float, price_in: float, price_out: float,
         cached_share: float = 0.0, price_cached: float = 0.0) -> float:
    """Dollars. Prices are dollars per million tokens."""
    fresh = tok_in * (1 - cached_share) * price_in
    cached = tok_in * cached_share * price_cached
    return (fresh + cached + tok_out * price_out) / 1e6


def show(results: dict[str, float]) -> None:
    for name, value in results.items():
        print(f"{name}: {value:,.6g}" if abs(value) < 1
              else f"{name}: {value:,.2f}")
