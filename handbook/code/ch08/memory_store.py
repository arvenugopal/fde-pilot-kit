"""Long-term memory: facts with a source and a date."""
from dataclasses import dataclass
from datetime import datetime


# [region facts]
@dataclass(frozen=True)
class Fact:
    user: str
    key: str                         # for example "delivery_city"
    value: str
    source: str                      # who said it, and where
    said_at: datetime                # with a time zone, not only a day
    expires_at: datetime | None = None


class FactStore:
    def __init__(self) -> None:
        self._facts: dict[tuple[str, str], list[Fact]] = {}

    def remember(self, fact: Fact) -> None:
        if fact.said_at.tzinfo is None:
            raise ValueError("said_at needs a time zone.")
        old = self._facts.setdefault((fact.user, fact.key), [])
        if fact not in old:
            old.append(fact)         # keep the old value, too
            old.sort(key=lambda f: f.said_at)

    def current(self, user: str, key: str, now: datetime) -> Fact | None:
        """The newest statement wins, not the one that arrived last."""
        facts = self._facts.get((user, key))
        if not facts:
            return None
        newest = facts[-1]
        if newest.expires_at and newest.expires_at <= now:
            return None              # do not go back to an older value
        return newest

    def history(self, user: str, key: str) -> list[Fact]:
        return list(self._facts.get((user, key), []))

    def forget_user(self, user: str) -> None:
        for place in [p for p in self._facts if p[0] == user]:
            del self._facts[place]
# [end facts]
