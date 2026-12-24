"""People with the same interests whom I have not met."""
from collections import Counter, defaultdict

# [region solution]
def build_index(interests: dict[str, set[str]]) -> dict[str, list[str]]:
    """In: person -> topics. Out: topic -> people."""
    people: dict[str, list[str]] = defaultdict(list)
    for person, topics in interests.items():
        for topic in topics:
            people[topic].append(person)
    return dict(people)


def suggest(me: str, interests: dict[str, set[str]],
            index: dict[str, list[str]], met: set[frozenset[str]],
            limit: int = 10) -> list[tuple[str, int]]:
    """Best match first. Same number of shared topics: by name."""
    shared: Counter[str] = Counter()
    for topic in interests.get(me, set()):
        shared.update(index.get(topic, []))
    found = [(person, count) for person, count in shared.items()
             if person != me and frozenset((me, person)) not in met]
    found.sort(key=lambda item: (-item[1], item[0]))
    return found[:limit]
# [end solution]
