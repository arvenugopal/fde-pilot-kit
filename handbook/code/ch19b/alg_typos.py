"""How different are two names? The edit distance."""


# [region solution]
def edit_distance(a: str, b: str) -> int:
    above = list(range(len(b) + 1))      # "" to b[:j]: insert j letters
    for i, letter_a in enumerate(a, start=1):
        row = [i]                        # a[:i] to "": delete i letters
        for j, letter_b in enumerate(b, start=1):
            row.append(min(
                above[j] + 1,                             # delete letter_a
                row[j - 1] + 1,                           # insert letter_b
                above[j - 1] + (letter_a != letter_b)))   # keep or replace
        above = row
    return above[-1]
# [end solution]
