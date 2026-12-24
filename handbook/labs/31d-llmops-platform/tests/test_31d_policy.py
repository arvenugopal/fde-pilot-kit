"""Lab 2: allow-lists, rate limits, quotas, budgets, PII masking."""

import pytest
from gw31d_keys import auth
from track31d_service.policy import TokenBucket, luhn_ok, mask_pii


def ask(client, who, model="chat-small", text="hi", rid=None, **kw):
    headers = auth(who)
    if rid:
        headers["x-request-id"] = rid
    return client.post("/v1/chat/completions", headers=headers, json={
        "model": model, "messages": [{"role": "user", "content": text}],
        **kw})


def test_bucket_allows_burst_then_refills(clock):
    b = TokenBucket(rate=2, burst=3, clock=clock)
    assert [b.take()[0] for _ in range(4)] == [True, True, True, False]
    ok, wait = b.take()
    assert not ok and wait == pytest.approx(0.5)
    clock.advance(0.5)
    assert b.take()[0]


def test_bucket_never_holds_more_than_burst(clock):
    b = TokenBucket(rate=10, burst=2, clock=clock)
    clock.advance(100)
    assert [b.take()[0] for _ in range(3)] == [True, True, False]


def test_model_allow_list(client):
    r = ask(client, "hr-bot", model="chat-large")
    assert r.status_code == 403
    assert r.json()["error"]["code"] == "model_not_allowed"


def test_rate_limit_returns_429_with_retry_after(client):
    codes = [ask(client, "hr-bot", rid=f"x{i}").status_code
             for i in range(4)]
    assert codes[:3] == [200, 200, 200] and codes[3] == 429
    r = ask(client, "hr-bot", rid="x9")
    assert r.headers["retry-after"] == "1"


def test_one_team_does_not_use_another_teams_bucket(client):
    for i in range(4):
        ask(client, "hr-bot", rid=f"h{i}")
    assert ask(client, "search", rid="s1").status_code == 200


def test_token_quota(client, clock, gateway):
    big = "word " * 900                       # about 1,125 tokens
    codes = []
    for i in range(6):
        clock.advance(1)
        r = ask(client, "hr-bot", text=big, rid=f"q{i}")
        codes.append(r.json().get("error", {}).get("code", 200))
    first = codes.index("quota_exceeded")
    assert first >= 3 and set(codes[:first]) == {200}
    assert set(codes[first:]) == {"quota_exceeded"}
    used = gateway.ledger.usage(gateway.s.teams["hr-bot"])["tokens"]
    assert used <= 5000


def test_money_budget(client, clock, gateway):
    codes = []
    for i in range(60):
        clock.advance(0.3)
        r = ask(client, "payments", model="chat-large", rid=f"m{i}",
                text="long answer please", max_tokens=8000)
        codes.append(r.status_code)
        if r.status_code == 429:
            assert r.json()["error"]["code"] == "budget_exceeded"
            break
    assert codes[-1] == 429
    used = gateway.ledger.usage(gateway.s.teams["payments"])
    assert used["usd"] <= 0.50


def test_budget_resets_the_next_day(client, clock, gateway):
    gateway.ledger.record("hr-bot", 4990, 0.0)
    assert ask(client, "hr-bot", rid="d1").status_code == 429
    clock.advance(86_400)
    assert ask(client, "hr-bot", rid="d2").status_code == 200


def test_luhn():
    assert luhn_ok("4111111111111111")
    assert not luhn_ok("1234567890123456")


def test_mask_pii_kinds():
    text, found = mask_pii("Card 4111 1111 1111 1111, NRIC S1234567D, "
                           "call +65 9123 4567, mail tan@example.com")
    assert text == ("Card [CARD], NRIC [NRIC], call [PHONE], mail "
                    "[EMAIL]")
    assert dict(found) == {"card": 1, "nric": 1, "phone": 1, "email": 1}


def test_mask_pii_leaves_order_numbers_and_amounts():
    text, found = mask_pii("Order 1234 5678 9012 3456 for SGD 2,400.")
    assert text == "Order 1234 5678 9012 3456 for SGD 2,400."
    assert not found


def test_provider_only_sees_masked_text(client):
    r = ask(client, "payments", text="My card is 4111 1111 1111 1111")
    content = r.json()["choices"][0]["message"]["content"]
    assert "4111" not in content and "[CARD]" in content
    assert 'gateway_pii_masked_total{kind="card"} 1' in \
        client.get("/metrics").text
