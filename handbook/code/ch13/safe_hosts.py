"""Exact host check for links and requests (Chapter 13)."""
from __future__ import annotations

from urllib.parse import urlsplit


# [region host]
def host_allowed(url: str, allowed: frozenset[str]) -> bool:
    if "\\" in url or any(ord(ch) <= 32 for ch in url):
        return False                 # browsers read these differently
    try:
        parts = urlsplit(url)
        port = parts.port            # raises ValueError if broken
    except ValueError:
        return False
    if parts.scheme != "https" or port not in (None, 443):
        return False
    if parts.username is not None or parts.password is not None:
        return False                 # https://good.example@evil.example
    return (parts.hostname or "") in allowed    # exact match only
# [end host]
