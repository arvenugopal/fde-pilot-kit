"""List prices in US dollars per million tokens, read on 23 Dec 2026.

Prices change. Check the vendor's page before you use them.
"""
# [region prices]
from dataclasses import dataclass


@dataclass(frozen=True)
class Price:
    """US dollars for one million tokens."""
    fresh: float      # normal input
    write: float      # input that is stored in the cache
    read: float       # input that comes from the cache
    output: float     # answer and thinking tokens


PRICES = {            # list prices, read on 23 Dec 2026
    "claude-sonnet-5-6": Price(2.00, 2.50, 0.10, 10.00),
    "gpt-6.2-sol": Price(2.00, 2.50, 0.10, 10.00),
    "gemini-helium": Price(1.50, 1.50, 0.075, 7.50),
}


def dollars(price: Price, fresh: int = 0, write: int = 0,
            read: int = 0, output: int = 0) -> float:
    """Price of one request or of any sum of tokens."""
    return (fresh * price.fresh + write * price.write
            + read * price.read + output * price.output) / 1_000_000
# [end prices]


# Small models, used in the cascade and break-even examples.
SMALL = {
    "claude-haiku-5-5": Price(0.10, 0.125, 0.01, 0.50),  # to 100K input
    "gpt-6-luna": Price(0.10, 0.125, 0.01, 0.50),
}
