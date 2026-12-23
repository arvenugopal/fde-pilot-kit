from fdekit.guardrails.pii import iban_ok, luhn_ok, mask, my_nric_ok, sg_nric_ok, verhoeff_ok


def _valid_aadhaar(prefix="23412341234"):
    return next(prefix + str(d) for d in range(10) if verhoeff_ok(prefix + str(d)))


def test_email_and_phone_masked_with_numbered_tags():
    r = mask("Reach me at jane.tan@example.com or +65 9123 4567, or jane@work.example")
    assert "jane.tan@example.com" not in r.text and "9123 4567" not in r.text
    assert "[EMAIL_1]" in r.text and "[EMAIL_2]" in r.text and "[PHONE_1]" in r.text
    assert r.kinds == ["EMAIL", "PHONE"]


def test_card_needs_valid_luhn():
    assert luhn_ok("4111111111111111")
    assert "[CREDIT_CARD_1]" in mask("card 4111 1111 1111 1111 please").text
    assert "4111 1111 1111 1112" in mask("ref 4111 1111 1111 1112").text  # fails Luhn, left alone


def test_singapore_nric_checksum():
    assert sg_nric_ok("S1234567D")
    assert not sg_nric_ok("S1234567A")
    assert "[SG_NRIC_1]" in mask("NRIC S1234567D on file").text
    assert "S1234567A" in mask("code S1234567A").text


def test_malaysia_mykad_needs_real_birth_date():
    assert my_nric_ok("900215-14-5678")
    assert not my_nric_ok("901345-14-5678")
    assert "[MY_NRIC_1]" in mask("IC 900215-14-5678").text


def test_aadhaar_verhoeff():
    good = _valid_aadhaar()
    bad = good[:-1] + str((int(good[-1]) + 1) % 10)
    assert "[IN_AADHAAR_1]" in mask(f"aadhaar {good[:4]} {good[4:8]} {good[8:]}").text
    assert not verhoeff_ok(bad)


def test_iban_mod97_and_pan_and_nino_and_ip():
    assert iban_ok("GB82 WEST 1234 5698 7654 32")
    assert not iban_ok("GB82 WEST 1234 5698 7654 33")
    r = mask("IBAN GB82 WEST 1234 5698 7654 32, PAN ABCDE1234F, NI AB123456C, host 10.20.30.40")
    assert {"IBAN", "IN_PAN", "UK_NINO", "IP_ADDRESS"} <= set(r.kinds)


def test_amounts_dates_and_policy_numbers_are_not_pii():
    text = "SSP is £123.25 a week for up to 28 weeks from 2026-04-06; 5.6 weeks of leave; order 20263318."
    r = mask(text)
    assert r.text == text and r.findings == []


def test_extra_patterns_from_config():
    r = mask("staff id EMP-004512 joined", extra={"employee_id": r"EMP-\d{6}"})
    assert "[EMPLOYEE_ID_1]" in r.text
