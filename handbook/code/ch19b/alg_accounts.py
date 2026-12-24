"""Group customer accounts that belong to the same person."""
from collections import defaultdict


# [region find]
class Groups:
    def __init__(self) -> None:
        self._above: dict[str, str] = {}

    def find(self, name: str) -> str:
        """The leader of the group. A new name is its own leader."""
        self._above.setdefault(name, name)
        while self._above[name] != name:
            self._above[name] = self._above[self._above[name]]   # shorten
            name = self._above[name]
        return name

    def join(self, a: str, b: str) -> None:
        self._above[self.find(a)] = self.find(b)
# [end find]


# [region solution]
def group_accounts(accounts: dict[str, list[str]]) -> list[list[str]]:
    """accounts: id -> contacts, such as 'mail:a@x.de' or 'tel:+49...'"""
    groups = Groups()
    first_owner: dict[str, str] = {}
    for account, contacts in accounts.items():
        for contact in contacts:
            owner = first_owner.setdefault(contact, account)
            groups.join(account, owner)
    members: dict[str, list[str]] = defaultdict(list)
    for account in accounts:             # also those without contacts
        members[groups.find(account)].append(account)
    return sorted(sorted(group) for group in members.values())
# [end solution]
