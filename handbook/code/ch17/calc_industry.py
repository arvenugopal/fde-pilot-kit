"""Checks every small calculation in Chapter 17."""


def bank_margin(loan: float, loan_rate: float, savings_rate: float) -> float:
    return loan * (loan_rate - savings_rate)


def combined_ratio(claims: float, costs: float, premiums: float) -> float:
    return (claims + costs) / premiums


def oee(availability: float, performance: float, quality: float) -> float:
    return availability * performance * quality


def gross_margin(net_price: float, buying_price: float) -> float:
    return (net_price - buying_price) / net_price


def lost_revenue(customers: int, churn: float, arpu: float) -> float:
    return customers * churn * arpu


def net_revenue_retention(start: float, up: float, down: float,
                          lost: float) -> float:
    return (start + up - down - lost) / start


WEEKEND_HOURS = [2, 3, 1, 2, 2, 1, 1]

if __name__ == "__main__":
    print("bank margin", round(bank_margin(100_000, 0.04, 0.015)))
    print("combined ratio", combined_ratio(70, 25, 100))
    print("OEE", round(oee(0.90, 0.95, 0.98), 4))
    print("gross margin", gross_margin(50, 30))
    print("customers lost", round(1_000_000 * 0.015))
    print("revenue lost", round(lost_revenue(1_000_000, 0.015, 20)))
    print("NRR", net_revenue_retention(10.0, 1.5, 0.5, 0.4))
    print("utilisation", 1500 / 2000)
    print("forwarder margin", (900 - 800) / 900)
    print("kWh", 10 * 3)
    print("weekend hours", sum(WEEKEND_HOURS))
