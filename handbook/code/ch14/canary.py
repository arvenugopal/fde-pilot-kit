"""Choose a release for a user: stable, weighted, easy to roll back."""
import hashlib
from collections.abc import Sequence
from dataclasses import dataclass

BUCKETS = 10_000


# [region canary]
@dataclass(frozen=True)
class Release:
    name: str
    prompt_version: str
    model_id: str
    share: int  # of 10,000 users, so 500 means 5%


def bucket(user_id: str, salt: str) -> int:
    """The same user and salt always give the same number."""
    if not user_id:
        raise ValueError("user_id is empty")
    digest = hashlib.sha256(f"{salt}:{user_id}".encode()).digest()
    return int.from_bytes(digest[:8], "big") % BUCKETS


def choose(user_id: str, releases: Sequence[Release], salt: str) -> Release:
    """Put the canary first. Then a larger share keeps its old users."""
    if any(release.share < 0 for release in releases):
        raise ValueError("a share is negative")
    if sum(release.share for release in releases) != BUCKETS:
        raise ValueError("shares must add up to 10,000")
    place = bucket(user_id, salt)
    for release in releases:
        if place < release.share:
            return release
        place -= release.share
    raise AssertionError("not reachable")
# [end canary]
