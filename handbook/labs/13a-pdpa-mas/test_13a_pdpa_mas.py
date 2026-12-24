"""Tests for lab 13a. All ids are invented and only made to pass the check.

    python3 -m pytest handbook/labs/13a-pdpa-mas
    LAB=solution python3 -m pytest handbook/labs/13a-pdpa-mas
"""

from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent

# Invented numbers that pass the check letter (made with check_letter).
VALID = ["S1234567D", "T0123456G", "F2345678T", "G7654321L",
         "M2468024P", "S9876543C", "T2233445F", "F0000001U", "G1112223Q"]


def test_valid_ids_pass(lab):
    for s in VALID:
        assert lab.nric_valid(s), s


def test_lower_case_and_spaces_are_fine(lab):
    assert lab.nric_valid(" s1234567d ")


def test_wrong_letter_fails(lab):
    assert not lab.nric_valid("S1234567A")
    assert not lab.nric_valid("G7654321N")


def test_bad_shape_fails(lab):
    for s in ["X1234567A", "S123456D", "S12345678D", "S1234567", "",
              "S12345A7D", None, 1234567]:
        assert not lab.nric_valid(s), s


def test_offset_matters(lab):
    # Same digits, different prefix: T adds 4 to the sum.
    assert lab.check_letter("S", "0123456") != lab.check_letter(
        "T", "0123456")


def test_mask_keeps_last_four(lab):
    out = lab.mask_nric("NRIC S1234567D, FIN g7654321l.")
    assert out == "NRIC *****567D, FIN *****321L."


def test_mask_also_hides_typos(lab):
    # A wrong check letter is still a person's id: mask by shape.
    assert "1234567" not in lab.mask_nric("id S1234567A")


def test_mask_leaves_other_text(lab):
    text = "Card ending 4421, ref AB1234567."
    assert lab.mask_nric(text) == text


def test_retention_due(lab):
    recs = [
        {"id": "b", "created": "2026-11-24"},
        {"id": "a", "created": "2026-10-01"},
        {"id": "c", "created": "2026-11-25"},
        {"id": "d", "created": "2026-01-01", "hold": True},
    ]
    assert lab.retention_due(recs, 30, "2026-12-24") == ["a", "b"]


def test_retention_accepts_date_object(lab):
    from datetime import date
    recs = [{"id": "x", "created": "2026-12-01"}]
    assert lab.retention_due(recs, 7, date(2026, 12, 8)) == ["x"]
    assert lab.retention_due(recs, 7, date(2026, 12, 7)) == []


def test_evidence_gaps(lab):
    controls = [
        {"id": "C2", "evidence": ["evidence/b.md", "evidence/c.md"]},
        {"id": "C1", "evidence": ["evidence/a.md"]},
    ]
    listing = ["./evidence/a.md", "evidence/b.md"]
    assert lab.evidence_gaps(controls, listing) == [("C2", "evidence/c.md")]


def test_controls_file_is_complete():
    data = yaml.safe_load((HERE / "controls.yaml").read_text())
    controls = data["controls"]
    assert len(controls) >= 12
    ids = [c["id"] for c in controls]
    assert len(ids) == len(set(ids))
    for c in controls:
        for field in ("rule", "source", "build", "evidence", "owner"):
            assert c.get(field), (c["id"], field)


def test_lab_folder_has_three_known_gaps(lab):
    controls = lab.load_controls()
    gaps = lab.evidence_gaps(controls, lab.listing())
    assert [g[0] for g in gaps] == ["C07", "C11", "C13"]
