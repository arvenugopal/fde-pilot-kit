"""Backtracking: all sets of invoices that a payment can cover."""


# [region solution]
def matching_sets(amounts: list[int], payment: int) -> list[list[int]]:
    """Positions of the invoices. All amounts must be above 0."""
    found: list[list[int]] = []
    chosen: list[int] = []

    def go(start: int, missing: int) -> None:
        if missing == 0 and chosen:
            found.append(chosen.copy())          # copy: chosen will change
            return
        for i in range(start, len(amounts)):
            if amounts[i] <= missing:            # else: a dead end, skip it
                chosen.append(i)                 # choose
                go(i + 1, missing - amounts[i])  # go deeper
                chosen.pop()                     # undo

    go(0, payment)
    return found
# [end solution]
