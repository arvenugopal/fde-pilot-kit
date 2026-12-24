"""The lowest rate that still finishes the nightly import."""
from alg_templates import first_true


# [region solution]
def minutes_needed(documents: list[int], rate: int) -> int:
    return sum((count + rate - 1) // rate for count in documents)


def lowest_rate(documents: list[int], minutes: int) -> int | None:
    """documents[i] = number of documents of client i."""
    if sum(count > 0 for count in documents) > minutes:
        return None                      # one minute per client is the least

    def works(rate: int) -> bool:
        return minutes_needed(documents, rate) <= minutes

    fastest = max(documents, default=0)  # more than this never helps
    return first_true(1, max(1, fastest), works)
# [end solution]
