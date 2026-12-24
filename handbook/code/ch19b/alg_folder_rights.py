"""Rights in a folder tree, with inheritance and time limits."""
from collections import defaultdict

Parents = dict[str, str | None]          # item -> its folder, root -> None
Rules = dict[tuple[str, str], list[tuple[bool, float, float]]]


# [region solution]
def can_open(user: str, item: str | None, now: float, parent: dict,
             rules: dict) -> bool:
    """rules[item, user] is a list of (allow, start, end)."""
    while item is not None:              # from the file up to the root
        active = [allow for allow, start, end in rules.get((item, user), [])
                  if start <= now < end]
        if active:
            return all(active)           # nearest level wins, a deny wins
        item = parent[item]
    return False                         # no rule at all: closed
# [end solution]


def all_open(user: str, now: float, parent: Parents, rules: Rules
             ) -> set[str]:
    """The follow-up: from the root down, carry the inherited answer."""
    children = defaultdict(list)
    for item, folder in parent.items():
        children[folder].append(item)
    result = set()
    stack = [(root, False) for root in children[None]]
    while stack:
        item, allowed = stack.pop()
        active = [allow for allow, start, end in rules.get((item, user), [])
                  if start <= now < end]
        if active:
            allowed = all(active)
        if allowed:
            result.add(item)
        stack += [(child, allowed) for child in children[item]]
    return result
