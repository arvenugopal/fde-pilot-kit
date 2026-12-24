"""Hosted API or own GPUs: where is the break-even point?"""
from prices import PRICES, SMALL, Price, dollars

HOURS_PER_MONTH = 730


# [region breakeven]
def own_cost_per_month(gpus: int, dollars_per_gpu_hour: float,
                       people: float) -> float:
    """GPUs run day and night, busy or not. People cost money too."""
    return gpus * dollars_per_gpu_hour * HOURS_PER_MONTH + people


def break_even_requests(own_cost: float, price: Price,
                        input_tokens: int, output_tokens: int) -> float:
    """Requests per month where both options cost the same."""
    per_request = dollars(price, fresh=input_tokens,
                          output=output_tokens)
    return own_cost / per_request


def per_second(per_month: float) -> float:
    """Average over the whole month, day and night."""
    return per_month / (HOURS_PER_MONTH * 3600)
# [end breakeven]


def main() -> None:
    offers = {"mid-size model (2/10)": PRICES["gpt-6.2-sol"],
              "small model (0.10/0.50)": SMALL["gpt-6-luna"]}
    for name, rate in (("GPU at 3.77 per hour", 3.77),
                       ("GPU at 7.89 per hour", 7.89)):
        own = own_cost_per_month(2, rate, people=2_500)
        print(f"{name}: own cost {own:,.0f} dollars per month")
        for offer, price in offers.items():
            n = break_even_requests(own, price, 3_000, 400)
            print(f"  {offer:<24}{n / 1e6:5.1f}M requests, read"
                  f" {per_second(n * 3_000):6,.0f},"
                  f" write {per_second(n * 400):5,.0f} tokens/s")


if __name__ == "__main__":
    main()
