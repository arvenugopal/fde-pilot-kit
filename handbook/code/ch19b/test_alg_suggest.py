import random

from alg_suggest import build_trie, suggest


def test_examples():
    root = build_trie(["Drill bits", "Cordless drill", "Drip tray",
                       "hammer hammerhead", "Straße map"], limit=2)
    assert suggest(root, "dri") == ["Drill bits", "Cordless drill"]
    assert suggest(root, "DRIP") == ["Drip tray"]
    assert suggest(root, "ham") == ["hammer hammerhead"]
    assert suggest(root, "strass") == ["Straße map"]
    assert suggest(root, "x") == suggest(root, "") == []


def test_random():
    for seed in range(600):
        rng = random.Random(seed)
        names = list(dict.fromkeys(
            " ".join("".join(rng.choices("aBü", k=rng.randint(1, 3)))
                     for _ in range(rng.randint(1, 2)))
            for _ in range(rng.randint(0, 7))))
        limit = rng.randint(1, 3)
        root = build_trie(names, limit)
        for prefix in ("a", "b", "ü", "ab", "Bü", "aab", "üü"):
            hits = [n for n in names if any(
                w.startswith(prefix.lower()) for w in n.lower().split())]
            assert suggest(root, prefix) == hits[:limit], seed
