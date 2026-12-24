"""Turns German and English text into comparable words."""
import re
import unicodedata
from collections.abc import Collection

# [region words]
UMLAUTS = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue"})
STOP = set("the a an of to for in on is are be can i you we it my do "
           "does how what when der die das den dem ein eine einen ich "
           "sie wir ist sind und oder fuer auf im in wie was wann "
           "bis zu mit".split())


def words(text: str) -> list[str]:
    """'Rückgabe E-21' -> ['rueckgabe', 'e-21']"""
    text = unicodedata.normalize("NFKC", text).casefold()
    text = text.translate(UMLAUTS)
    found = re.findall(r"[^\W_]+(?:[-.,][^\W_]+)*", text)
    return [w for w in found if w not in STOP]


def compound_parts(word: str, known: Collection[str],
                   shortest: int = 4) -> list[str]:
    """'akkugarantie' -> ['akku', 'garantie'], if both are known."""
    if len(word) > 40:                        # keeps strange text fast
        return []
    for cut in range(len(word) - shortest, shortest - 1, -1):
        head, tail = word[:cut], word[cut:]
        if head not in known and head.endswith("s"):
            head = head[:-1]                  # linking s, as in
        if len(head) < shortest or head not in known:
            continue                          # "transportSkosten"
        rest = ([tail] if tail in known
                else compound_parts(tail, known, shortest))
        if rest:
            return [head] + rest
    return []


def variants(word: str, known: Collection[str]) -> list[str]:
    """'akku-garantie' -> ['akkugarantie', 'akku', 'garantie'] and
    'e-21' -> ['e21']. These forms go into the index as well."""
    forms = []
    if not word.isalnum():
        parts = re.split(r"[-.,]", word)
        forms = ["".join(parts)] + [
            p for p in parts
            if p.isalpha() and len(p) > 2 and p not in STOP]
    forms += [p for w in [word] + forms for p in compound_parts(w, known)]
    return list(dict.fromkeys(forms))
# [end words]
