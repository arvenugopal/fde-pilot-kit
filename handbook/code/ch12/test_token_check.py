import json
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa
from jwt.algorithms import RSAAlgorithm

from token_check import (JwksKeys, KeysUnavailable, NotAllowed, StaticKeys,
                         TokenRejected, TokenVerifier, User)

ISSUER = "https://login.example.com/oauth2/aus1"
AUDIENCE = "api://policy-assistant"
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
EC_KEY = ec.generate_private_key(ec.SECP256R1())
SCOPE = "assistant.ask"
VERIFIER = TokenVerifier(
    StaticKeys({"k1": KEY.public_key(), "ec": EC_KEY.public_key()}),
    ISSUER, AUDIENCE, SCOPE)


def make(key=KEY, kid="k1", alg="RS256", drop=(), **changes):
    now = int(time.time())
    claims = {"iss": ISSUER, "aud": AUDIENCE, "sub": "user-7",
              "iat": now, "exp": now + 600, "scp": [SCOPE],
              "groups": ["finance-emea"]}
    claims.update(changes)
    for name in drop:
        claims.pop(name)
    headers = {"kid": kid} if kid else {}
    return jwt.encode(claims, key, algorithm=alg, headers=headers)


def reason(token: str) -> str:
    with pytest.raises(TokenRejected) as caught:
        VERIFIER.verify(token)
    return str(caught.value)


def test_good_token():
    expected = User("user-7", frozenset({"finance-emea"}))
    assert VERIFIER.verify(make()) == expected


def test_wrong_signature():
    assert reason(make(key=OTHER_KEY)) == "InvalidSignatureError"


def test_changed_payload():
    head, body, sign = make().split(".")
    _, other_body, _ = make(groups=["legal"]).split(".")
    assert reason(f"{head}.{other_body}.{sign}") == "InvalidSignatureError"


def test_wrong_issuer():
    bad = make(iss="https://evil.example.com")
    assert reason(bad) == "InvalidIssuerError"


def test_wrong_audience_for_example_an_id_token():
    assert reason(make(aud="client-id-123")) == "InvalidAudienceError"


def test_audience_can_be_a_list():
    assert VERIFIER.verify(make(aud=[AUDIENCE, "other"])).subject == "user-7"


def test_expired():
    old = int(time.time()) - 120
    assert reason(make(exp=old)) == "ExpiredSignatureError"


def test_small_clock_difference_is_accepted():
    now = int(time.time())
    VERIFIER.verify(make(exp=now - 30))
    VERIFIER.verify(make(iat=now + 30, nbf=now + 30))


def test_not_valid_yet():
    later = int(time.time()) + 300
    assert reason(make(nbf=later)) == "ImmatureSignatureError"


@pytest.mark.parametrize("claim", ["exp", "iss", "aud", "sub"])
def test_missing_claims(claim):
    assert reason(make(drop=[claim])) == "MissingRequiredClaimError"


def test_alg_none_is_refused():
    token = make(key=None, alg="none")
    assert reason(token) == "InvalidAlgorithmError"


def test_public_key_used_as_shared_secret_is_refused():
    # The old "algorithm confusion" attack: HS256 with the public key.
    import base64
    import hashlib
    import hmac
    pem = KEY.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo)

    def b64(raw: bytes) -> str:
        return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()
    head = b64(json.dumps({"alg": "HS256", "kid": "k1"}).encode())
    body = make().split(".")[1]
    mac = hmac.new(pem, f"{head}.{body}".encode(), hashlib.sha256)
    token = f"{head}.{body}.{b64(mac.digest())}"
    assert reason(token) == "InvalidAlgorithmError"


def test_unknown_or_missing_key_id():
    assert reason(make(kid="k9")) == "unknown key id"
    assert reason(make(kid=None)) == "no key id"


@pytest.mark.parametrize(
    "text", ["", "abc", "a.b.c", "é.é.é", "a" * 100_000])
def test_garbage(text):
    reason(text)


def test_groups_shapes():
    assert VERIFIER.verify(make(groups="legal")).groups == {"legal"}
    assert VERIFIER.verify(make(groups=[])).groups == frozenset()
    assert VERIFIER.verify(make(drop=["groups"])).groups == frozenset()
    twice = make(groups=["Büro", "Büro"])
    assert VERIFIER.verify(twice).groups == {"Büro"}
    assert "wrong type" in reason(make(groups=7))
    assert "wrong type" in reason(make(groups=[{"id": 1}]))


@pytest.mark.parametrize("claims", [
    {"_claim_names": {"groups": "src1"}}, {"hasgroups": True}])
def test_entra_group_overage_is_not_read_as_no_groups(claims):
    with pytest.raises(NotAllowed, match="directory"):
        VERIFIER.verify(make(drop=["groups"], **claims))


@pytest.mark.parametrize("odd", [7, "groups", ["groups"], None])
def test_odd_claim_names_do_not_crash(odd):
    VERIFIER.verify(make(_claim_names=odd))


@pytest.mark.parametrize("claims", [
    {"scp": f"openid {SCOPE}"}, {"scp": ["openid", SCOPE]}])
def test_scope_as_text_and_as_list(claims):
    assert VERIFIER.verify(make(**claims)).subject == "user-7"


@pytest.mark.parametrize("scp", ["", [], ["other"], 7, None, SCOPE + "X",
                                 {SCOPE: 1}])
def test_missing_or_wrong_scope(scp):
    with pytest.raises(NotAllowed, match="scope"):
        VERIFIER.verify(make(scp=scp))


def test_id_token_with_our_audience_is_refused():
    # Possible when the web app and the API share one registration.
    with pytest.raises(NotAllowed):
        VERIFIER.verify(make(drop=["scp"], nonce="abc"))


def test_key_of_another_kind_is_a_bad_token_not_a_crash():
    assert reason(make(kid="ec")) == "TypeError"


class JwksServer:
    """A small login provider that serves its public keys."""

    def __init__(self) -> None:
        self.keys, self.calls = {"k1": KEY}, 0
        self.status, self.fixed_answer = 200, None
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                outer.calls += 1
                items = [dict(json.loads(RSAAlgorithm.to_jwk(
                    key.public_key())), kid=kid, use="sig", alg="RS256")
                    for kid, key in outer.keys.items()]
                data = json.dumps({"keys": items}).encode()
                if outer.fixed_answer is not None:
                    data = outer.fixed_answer
                self.send_response(outer.status)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass
        self.http = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.http.server_port}/keys"
        threading.Thread(target=self.http.serve_forever, daemon=True).start()


def test_jwks_cache_and_key_rotation(monkeypatch):
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    server = JwksServer()
    verifier = TokenVerifier(JwksKeys(server.url, cooldown_s=0),
                             ISSUER, AUDIENCE, SCOPE)
    for _ in range(5):
        verifier.verify(make())
    assert server.calls == 1  # one request, then the cache
    server.keys["k2"] = OTHER_KEY  # the provider adds a new key
    verifier.verify(make(key=OTHER_KEY, kid="k2"))
    assert server.calls == 2
    server.http.shutdown()


def test_made_up_key_ids_do_not_flood_the_provider(monkeypatch):
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    server = JwksServer()
    verifier = TokenVerifier(JwksKeys(server.url), ISSUER, AUDIENCE, SCOPE)
    verifier.verify(make())
    for number in range(20):
        with pytest.raises(TokenRejected, match="unknown key id"):
            verifier.verify(make(kid=f"made-up-{number}"))
    assert server.calls == 1
    server.http.shutdown()


def test_provider_down_is_not_a_bad_token(monkeypatch):
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    verifier = TokenVerifier(JwksKeys("http://127.0.0.1:9/keys"),
                             ISSUER, AUDIENCE, SCOPE)
    with pytest.raises(KeysUnavailable):
        verifier.verify(make())


@pytest.mark.parametrize("status, answer", [
    (200, b"<html>Please log in to the proxy</html>"), (200, b""),
    (200, b'{"error": "blocked"}'), (500, b"{}"), (407, b"")])
def test_no_usable_keys_is_503(monkeypatch, status, answer):
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    server = JwksServer()
    server.status, server.fixed_answer = status, answer
    verifier = TokenVerifier(JwksKeys(server.url), ISSUER, AUDIENCE, SCOPE)
    with pytest.raises(KeysUnavailable):
        verifier.verify(make())
    server.http.shutdown()
