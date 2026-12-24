import random
import subprocess
import sys
from pathlib import Path

import pytest

from entity_resolution import (SALESFORCE, SAP, TRUTH, Company, clean_name,
                               match, name_similarity, precision_recall,
                               score)


@pytest.mark.parametrize("raw,want", [
    ("Müller & Söhne GmbH", "mueller soehne"),
    ("MU\u0308LLER Söhne", "mueller soehne"),     # ü as u + accent
    ("Café Größe Co. KG", "cafe groesse"),
    ("ACME Tools B.V.", "acme tools"),
    ("AG", "ag"), ("", ""), ("  ", ""),
    ("شركة النور", "شركة النور"),
])
def test_clean_name(raw, want):
    assert clean_name(raw) == want


def test_worked_example():
    rows = {(r[0], r[1]): (r[2], r[3]) for r in match(SAP, SALESFORCE)}
    assert rows == {
        ("0000104711", "ACC-1"): (1.0, "auto"),
        ("0000104800", "ACC-2"): (0.74, "review"),
        ("0000104900", "ACC-3"): (0.8, "review"),
        ("0000105000", "ACC-4"): (0.78, "review"),
        ("0000104712", "ACC-5"): (1.0, "auto")}
    assert precision_recall(match(SAP, SALESFORCE), TRUTH) == (1.0, 0.5)


def test_hand_calculation_in_the_text():
    # "nordwind energie" and "nordwind energy": 14 letters in common
    assert name_similarity("Nordwind Energie AG",
                           "Nordwind Energy AG") == pytest.approx(
                               2 * 14 / (16 + 15))


def test_empty_input_and_empty_names():
    assert match([], SALESFORCE) == [] and match(SAP, []) == []
    a, b = Company("1", "", "01067"), Company("2", "", "01067")
    assert score(a, b)[0] < 0.6
    assert precision_recall([], set()) == (1.0, 1.0)


def test_different_vat_ids_never_match_automatically():
    a = Company("1", "Nord GmbH", "20095", "DE111111111", "n.example")
    b = Company("2", "Nord GmbH", "20095", "DE222222222", "n.example")
    assert [r[3] for r in match([a], [b])] == ["review"]


def test_same_vat_but_other_name_goes_to_review():
    a = Company("1", "Alpha", vat="DE111111111")
    b = Company("2", "Zoo Quux", vat="DE 111 111 111")
    assert [r[3] for r in match([a], [b])] == ["review"]


def test_duplicate_customer_goes_to_review():
    a1 = Company("1", "Nord GmbH", vat="DE111111111")
    a2 = Company("2", "Nord GmbH", vat="DE111111111")
    b = Company("9", "Nord GmbH", vat="DE111111111")
    assert [r[3] for r in match([a1, a2], [b])] == ["review", "review"]


def test_printed_output_is_current():
    here = Path(__file__).parent
    out = subprocess.run([sys.executable, "entity_resolution.py"], cwd=here,
                         capture_output=True, text=True, check=True)
    assert out.stdout == (here / "out_er.txt").read_text()


def test_similarity_does_not_depend_on_the_order():
    rnd = random.Random(3)
    words = ["service", "energy", "energie", "nord", "müller", "logistik",
             "maschinenbau", "gmbh", "bäckerei", "wind"]
    for _ in range(3000):
        a = " ".join(rnd.sample(words, rnd.randint(1, 3)))
        b = " ".join(rnd.sample(words, rnd.randint(1, 3)))
        assert name_similarity(a, b) == name_similarity(b, a)


def test_one_customer_with_two_accounts_goes_to_review():
    a = Company("1", "Nord GmbH", vat="DE111111111")
    b1 = Company("8", "Nord GmbH", vat="DE111111111")
    b2 = Company("9", "Nord", vat="DE111111111")
    assert [r[3] for r in match([a], [b1, b2])] == ["review", "review"]


def test_free_mail_domain_gives_no_points():
    a = Company("1", "Bäckerei Schulze", "04109", "", "gmail.com")
    b = Company("2", "Bäckerei Schulte", "04109", "", "gmail.com")
    points, why = score(a, b)
    assert points < 0.85 and "domain" not in why
