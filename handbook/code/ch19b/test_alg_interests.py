import random

from alg_interests import build_index, suggest


def test_examples():
    # [region tests]
    interests = {"Ana": {"ml", "jazz", "chess"}, "Ben": {"ml", "jazz"},
                 "Cem": {"jazz"}, "Dua": {"ml", "chess"}, "Eva": set()}
    index = build_index(interests)
    met = {frozenset(("Ben", "Ana"))}         # they know each other
    assert suggest("Ana", interests, index, met) == [("Dua", 2), ("Cem", 1)]
    assert suggest("Ben", interests, index, met) == [("Cem", 1), ("Dua", 1)]
    assert suggest("Eva", interests, index, met) == []     # no interests
    # [end tests]
    assert suggest("Zoe", interests, index, met) == []     # unknown person


def slow(me, interests, met, limit):
    found = []
    for person in interests:
        same = len(interests.get(me, set()) & interests[person])
        if person != me and same and {me, person} not in met:
            found.append((person, same))
    found.sort(key=lambda x: x[0])
    found.sort(key=lambda x: x[1], reverse=True)
    return found[:limit]


def test_random():
    for seed in range(1000):
        rng = random.Random(seed)
        people = "ABCDEFG"[:rng.randint(1, 7)]
        interests = {p: {t for t in "wxyz" if rng.random() < 0.4}
                     for p in people}
        met = {frozenset((a, b)) for a in people for b in people
               if a < b and rng.random() < 0.3}
        index = build_index(interests)
        for me in people:
            limit = rng.randint(0, 5)
            assert suggest(me, interests, index, met, limit) == slow(
                me, interests, met, limit), seed
