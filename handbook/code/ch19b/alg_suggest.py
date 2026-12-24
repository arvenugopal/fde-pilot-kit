"""Search suggestions while the user types."""


# [region solution]
def build_trie(best_first: list[str], limit: int) -> dict:
    root: dict = {}
    for name in best_first:
        for word in name.casefold().split():
            node = root
            for letter in word:
                node = node.setdefault(letter, {"top": []})
                if len(node["top"]) < limit and name not in node["top"]:
                    node["top"].append(name)
    return root


def suggest(root: dict, typed: str) -> list[str]:
    node = root
    for letter in typed.casefold():
        if letter not in node:
            return []
        node = node[letter]
    return list(node.get("top", []))
# [end solution]
