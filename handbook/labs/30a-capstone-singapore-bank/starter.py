"""Capstone core functions (your exercise).

The app in app/assistant.py calls these four functions:
  chunk        cut a policy into passages with overlap
  bm25_scores  score passages for a question (keyword search)
  allowed      may this staff role read this document?
  mask_pii     hide NRIC/FIN, phone numbers and email addresses

Fill in the TODO functions, then run the gate:
  python3 handbook/labs/30a-capstone-singapore-bank/evaluate.py --impl starter
"""

import math
import re
from collections import Counter

ROLES = {"teller", "branch_manager", "compliance", "hr"}


# [region chunk]
def chunk(text, size=80, overlap=20):
    """Split text into passages of `size` words; neighbours share
    `overlap` words. The last passage may be shorter."""
    # TODO: split into words; step = size - overlap; join
    # words[start:start + size]; stop after the last word.
    raise NotImplementedError("TODO: word windows with overlap")
# [end chunk]


# [region bm25]
def bm25_scores(query_tokens, docs_tokens, k1=1.5, b=0.75):
    """BM25 score of each document (a list of tokens) for the query."""
    # TODO: idf = log(1 + (n - df + 0.5) / (df + 0.5)); add
    # idf * f * (k1 + 1) / (f + k1 * (1 - b + b * len / avg)).
    raise NotImplementedError("TODO: sum idf * tf part per term")
# [end bm25]


# [region allowed]
def allowed(doc, role):
    """True if `role` may read `doc`. Unknown roles read nothing."""
    # TODO: unknown role -> False; True when "all" or the role
    # is in doc["roles"].
    raise NotImplementedError("TODO: check ROLES, then doc roles")
# [end allowed]


# [region mask]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
NRIC = re.compile(r"\b[STFGMstfgm]\d{7}[A-Za-z]\b")
PHONE = re.compile(r"(?<!\d)(\+65[ -]?)?[689]\d{3}[ -]?\d{4}(?!\d)")


def mask_pii(text):
    """Replace emails, NRIC/FIN numbers and Singapore phone numbers."""
    # TODO: replace EMAIL, then NRIC, then PHONE with
    # [EMAIL], [NRIC] and [PHONE].
    raise NotImplementedError("TODO: EMAIL, NRIC, PHONE subs")
# [end mask]


def main():
    print(chunk("a b c d e f g h i j", size=4, overlap=1))
    docs = [["card", "fee", "free"], ["transfer", "limit"], ["card"]]
    print([round(s, 3) for s in bm25_scores(["card", "fee"], docs)])
    doc = {"roles": ["branch_manager"]}
    print(allowed(doc, "teller"), allowed(doc, "branch_manager"))
    print(mask_pii("Call +65 9123 4567 or a.tan@example.com, S1234567D"))


if __name__ == "__main__":
    main()
