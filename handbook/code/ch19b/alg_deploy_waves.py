"""Deploy services in the right order, as parallel as possible."""
from collections import defaultdict


# [region solution]
def deploy_waves(needs: dict[str, list[str]]) -> list[list[str]]:
    """needs: service -> the services that must run before it."""
    names = set(needs) | {n for before in needs.values() for n in before}
    waiting = {name: len(set(needs.get(name, []))) for name in names}
    used_by: dict[str, list[str]] = defaultdict(list)
    for name in needs:
        for other in set(needs[name]):   # a set, if one is listed twice
            used_by[other].append(name)

    waves = []
    wave = sorted(name for name in names if waiting[name] == 0)
    while wave:
        waves.append(wave)
        next_wave = []
        for name in wave:
            for user in used_by[name]:
                waiting[user] -= 1
                if waiting[user] == 0:
                    next_wave.append(user)
        wave = sorted(next_wave)

    left = {name for name in names if waiting[name] > 0}
    if left:
        raise ValueError("cycle: " + " -> ".join(find_cycle(needs, left)))
    return waves
# [end solution]


# [region cycle]
def find_cycle(needs: dict[str, list[str]], left: set[str]) -> list[str]:
    """Each name in `left` needs another name in `left`. Follow it."""
    position: dict[str, int] = {}
    name = min(left)
    while name not in position:
        position[name] = len(position)
        name = min(other for other in needs[name] if other in left)
    path = list(position)[position[name]:]
    return path + [name]
# [end cycle]


# [region time]
def total_minutes(needs: dict[str, list[str]],
                  minutes: dict[str, int]) -> int:
    finished: dict[str, int] = {}
    for wave in deploy_waves(needs):
        for name in wave:
            start = max((finished[other] for other in needs.get(name, [])),
                        default=0)
            finished[name] = start + minutes[name]
    return max(finished.values(), default=0)
# [end time]
