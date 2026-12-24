"""Tests for the guardrails lab. All IDs and numbers are invented."""


def test_luhn(lab):
    assert lab.luhn_ok("4111111111111111")
    assert lab.luhn_ok("4111 1111 1111 1111")
    assert not lab.luhn_ok("4111111111111112")
    assert lab.luhn_ok("17893729974")      # the textbook example
    assert not lab.luhn_ok("7")


def test_mask_email_and_sg_id(lab):
    out = lab.mask_pii("I am S1234567D, FIN G7654321K, a.b@x.com.sg")
    assert out == "I am [NRIC], FIN [NRIC], [EMAIL]"


def test_mask_mykad_with_and_without_dashes(lab):
    assert lab.mask_pii("IC 900101-14-5678") == "IC [MYKAD]"
    assert lab.mask_pii("IC 900101145678") == "IC [MYKAD]"


def test_mykad_needs_a_real_date(lab):
    # Month 13 is not a date, so this is probably an order number.
    assert lab.mask_pii("Ref 901301145678") == "Ref 901301145678"


def test_mask_cards_only_when_luhn_valid(lab):
    assert lab.mask_pii("card 4111-1111-1111-1111") == "card [CARD]"
    assert "[CARD]" not in lab.mask_pii("ref 4111111111111112")


def test_mask_phones(lab):
    out = lab.mask_pii("SG +65 9123 4567, MY +60 12-345 6789, 8123 4567")
    assert out == "SG [PHONE], MY [PHONE], [PHONE]"


def test_mask_keeps_short_numbers(lab):
    assert lab.mask_pii("Order 4471 costs 120 dollars") == \
        "Order 4471 costs 120 dollars"


def test_validate_json_ok_and_fenced(lab):
    ok, data = lab.validate_json('{"a": 1, "b": 2}', ["a", "b"])
    assert ok and data == {"a": 1, "b": 2}
    ok, data = lab.validate_json('```json\n{"a": 1}\n```', ["a"])
    assert ok and data["a"] == 1


def test_validate_json_errors(lab):
    ok, err = lab.validate_json("Sure! {a: 1}", ["a"])
    assert not ok and err.startswith("not JSON")
    ok, err = lab.validate_json('{"a": 1}', ["a", "b"])
    assert not ok and err == "missing fields: b"
    ok, err = lab.validate_json("[1, 2]", [])
    assert not ok and err == "not a JSON object"


def test_retries_send_the_error_back(lab):
    seen = []
    answers = iter(['{"x": 1}', '{"x": 1, "y": 2}'])

    def model(prompt):
        seen.append(prompt)
        return next(answers)

    result = lab.call_with_retries(model, "Give JSON", ["x", "y"])
    assert result == {"ok": True, "data": {"x": 1, "y": 2},
                      "attempts": 2}
    assert "missing fields: y" in seen[1]


def test_retries_give_up(lab):
    result = lab.call_with_retries(lambda p: "nope", "q", ["x"], 2)
    assert result["ok"] is False and result["attempts"] == 2


def test_on_topic(lab):
    assert lab.on_topic("Where is my order?")
    assert lab.on_topic("Two helmets please")
    assert not lab.on_topic("Tell me a joke about cats")


def test_registry_versions_and_hash(lab):
    reg = lab.PromptRegistry()
    assert reg.register("s", "A", "first") == "1.0.0"
    assert reg.register("s", "B", "fix") == "1.0.1"
    assert reg.register("s", "C", "feature", bump="minor") == "1.1.0"
    assert reg.register("s", "D", "breaking", bump="major") == "2.0.0"
    assert reg.register("s", "D", "same text") == "2.0.0"
    entry = reg.get("s", "1.0.1")
    assert entry["template"] == "B"
    assert len(entry["sha256"]) == 64
    assert reg.get("s")["version"] == "2.0.0"


def test_registry_diff(lab):
    reg = lab.PromptRegistry()
    reg.register("s", "line one\nline two", "first")
    reg.register("s", "line one\nline 2", "edit")
    diff = reg.diff("s", "1.0.0", "1.0.1")
    assert "-line two" in diff and "+line 2" in diff


def test_gate_blocks_group_drop(lab):
    old = {"returns": 0.92, "repairs": 0.88, "malay": 0.85}
    new = {"returns": 0.95, "repairs": 0.90, "malay": 0.79}
    gate = lab.release_gate(old, new, max_drop=0.02)
    assert gate["passed"] is False
    assert gate["reasons"][0].startswith("malay")


def test_gate_passes_small_noise(lab):
    old = {"a": 0.90, "b": 0.80}
    new = {"a": 0.89, "b": 0.83}
    assert lab.release_gate(old, new, 0.02) == {"passed": True,
                                                 "reasons": []}


def test_gate_missing_group(lab):
    gate = lab.release_gate({"a": 0.9, "b": 0.9}, {"a": 0.95}, 0.05)
    assert gate["passed"] is False
    assert "b: no score" in gate["reasons"]
