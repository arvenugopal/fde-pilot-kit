"""Upgrade numbers with a budget, then maximise the bitwise AND of k."""


# [region solution]
def cost_to_cover(number: int, mask: int) -> int:
    """How much must we add until number has every 1 bit of mask?"""
    missing = mask & ~number
    if missing == 0:
        return 0
    low = (1 << missing.bit_length()) - 1    # highest missing bit and below
    return (mask & low) - (number & low)


def best_and(numbers: list[int], budget: int, k: int) -> int:
    answer = 0
    top = (max(numbers) + budget).bit_length()
    for bit in reversed(range(top)):         # the highest bit first
        want = answer | (1 << bit)
        costs = sorted(cost_to_cover(number, want) for number in numbers)
        if sum(costs[:k]) <= budget:         # the k cheapest are enough
            answer = want
    return answer
# [end solution]
