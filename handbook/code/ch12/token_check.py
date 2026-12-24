"""Check an access token (a signed JWT) and read the user from it."""
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Protocol

import jwt  # the PyJWT library


# [region types]
class TokenRejected(Exception):
    """Bad token: answer 401. The reason is only for our log."""


class NotAllowed(Exception):
    """Good token, but it does not open this door: answer 403."""


class KeysUnavailable(Exception):
    """We could not load the provider's keys: answer 503."""


@dataclass(frozen=True)
class User:
    subject: str
    groups: frozenset[str]


class KeyStore(Protocol):
    def public_key(self, key_id: str) -> Any:
        """Return the key, or raise KeyError if the id is unknown."""
# [end types]


class StaticKeys:
    """Keys in memory. Used in the tests."""

    def __init__(self, keys: Mapping[str, Any]) -> None:
        self._keys = dict(keys)

    def public_key(self, key_id: str) -> Any:
        return self._keys[key_id]


# [region jwks]
class JwksKeys:
    """Public keys from the login provider, kept in a cache."""

    def __init__(self, jwks_url: str, cooldown_s: float = 30) -> None:
        # An unknown key id starts a new download, but not more often
        # than cooldown_s. So made-up ids cannot flood the provider.
        self._client = jwt.PyJWKClient(
            jwks_url, timeout=5, cooldown_duration=cooldown_s)

    def public_key(self, key_id: str) -> Any:
        try:
            return self._client.get_signing_key(key_id).key
        except (jwt.PyJWKClientConnectionError, jwt.PyJWKSetError,
                ValueError) as error:
            # Network problem, or a proxy sent a web page and no keys.
            raise KeysUnavailable(str(error)) from error
        except jwt.PyJWKClientError as error:
            raise KeyError(key_id) from error
# [end jwks]


# [region verify]
class TokenVerifier:
    def __init__(self, keys: KeyStore, issuer: str, audience: str,
                 scope: str, clock_skew_s: int = 60) -> None:
        self._keys = keys
        self._issuer = issuer
        self._audience = audience
        self._scope = scope
        self._skew = clock_skew_s

    def verify(self, token: str) -> User:
        try:
            key_id = jwt.get_unverified_header(token).get("kid")
            if not key_id:
                raise TokenRejected("no key id")
            claims = jwt.decode(
                token,
                self._keys.public_key(key_id),
                algorithms=["RS256"],  # our choice, never the token's
                issuer=self._issuer,
                audience=self._audience,
                leeway=self._skew,
                options={"require": ["exp", "iss", "aud", "sub"]},
            )
        except KeyError as error:
            raise TokenRejected("unknown key id") from error
        except (jwt.InvalidTokenError, jwt.InvalidKeyError,
                TypeError) as error:  # TypeError: key of another kind
            raise TokenRejected(type(error).__name__) from error
        if self._scope not in read_scopes(claims):
            raise NotAllowed("the scope is missing")
        return User(claims["sub"], read_groups(claims))
# [end verify]


# [region groups]
def read_scopes(claims: Mapping[str, Any]) -> list[str]:
    """Okta sends a list, Entra one text with spaces between."""
    scopes = claims.get("scp", claims.get("scope", []))
    if isinstance(scopes, str):
        return scopes.split()
    return scopes if isinstance(scopes, list) else []


def read_groups(claims: Mapping[str, Any]) -> frozenset[str]:
    names = claims.get("_claim_names")
    if claims.get("hasgroups") or (
            isinstance(names, dict) and "groups" in names):
        # Microsoft Entra ID leaves out a very long list of groups.
        raise NotAllowed("groups must be read from the directory")
    groups = claims.get("groups", [])
    if isinstance(groups, str):  # some providers send one text value
        groups = [groups]
    if not isinstance(groups, list) or not all(
            isinstance(group, str) for group in groups):
        raise TokenRejected("groups claim has a wrong type")
    return frozenset(groups)
# [end groups]
