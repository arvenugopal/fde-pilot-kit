"""Capstone core functions (worked answer).

The app in app/assistant.py calls these four functions:
  chunk        cut a policy into passages with overlap
  bm25_scores  score passages for a question (keyword search)
  allowed      may this staff role read this document?
  mask_pii     hide NRIC/FIN, phone numbers and email addresses

Run: python3 handbook/labs/30a-capstone-singapore-bank/solution.py
"""

import math
import re
from collections import Counter

ROLES = {"teller", "branch_manager", "compliance", "hr"}


# [region chunk]
def chunk(text, size=80, overlap=20):
    """Split text into passages of `size` words; neighbours share
    `overlap` words. The last passage may be shorter."""
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("need size > 0 and 0 <= overlap < size")
    words = text.split()
    if not words:
        return []
    step = size - overlap
    out = []
    for start in range(0, len(words), step):
        out.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
    return out
# [end chunk]


# [region bm25]
def bm25_scores(query_tokens, docs_tokens, k1=1.5, b=0.75):
    """BM25 score of each document (a list of tokens) for the query."""
    n = len(docs_tokens)
    if n == 0:
        return []
    avg_len = sum(len(d) for d in docs_tokens) / n or 1.0
    df = Counter()
    for d in docs_tokens:
        df.update(set(d))
    scores = []
    for d in docs_tokens:
        tf = Counter(d)
        s = 0.0
        for q in set(query_tokens):
            if q not in tf:
                continue
            idf = math.log(1 + (n - df[q] + 0.5) / (df[q] + 0.5))
            f = tf[q]
            norm = f + k1 * (1 - b + b * len(d) / avg_len)
            s += idf * f * (k1 + 1) / norm
        scores.append(s)
    return scores
# [end bm25]


# [region allowed]
def allowed(doc, role):
    """True if `role` may read `doc`. Unknown roles read nothing."""
    if role not in ROLES:
        return False
    roles = doc.get("roles") or []
    return "all" in roles or role in roles
# [end allowed]


# [region mask]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
NRIC = re.compile(r"\b[STFGMstfgm]\d{7}[A-Za-z]\b")
PHONE = re.compile(r"(?<!\d)(\+65[ -]?)?[689]\d{3}[ -]?\d{4}(?!\d)")


def mask_pii(text):
    """Replace emails, NRIC/FIN numbers and Singapore phone numbers."""
    text = EMAIL.sub("[EMAIL]", text)
    text = NRIC.sub("[NRIC]", text)
    return PHONE.sub("[PHONE]", text)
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
