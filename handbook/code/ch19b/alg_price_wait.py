"""For each day: how long until the price was higher?"""


# [region solution]
def days_until_higher(prices: list[int]) -> list[int | None]:
    wait: list[int | None] = [None] * len(prices)
    open_days: list[int] = []            # days that still wait
    for day, price in enumerate(prices):
        while open_days and prices[open_days[-1]] < price:
            earlier = open_days.pop()
            wait[earlier] = day - earlier
        open_days.append(day)
    return wait
# [end solution]
