"""The book prints these files. They must be what the program says today."""
import pytest

from council.__main__ import main

from ch25_helpers import DATA

OUT = DATA.parent / "out"


def output(capsys, *args):
    assert main(list(args)) == 0
    return capsys.readouterr().out


def test_evaluation_table(capsys):
    now = output(capsys, "eval")
    assert now == (OUT / "eval.txt").read_text("utf-8")
    for row in (OUT / "eval_table.txt").read_text("utf-8").splitlines():
        assert row in now.splitlines()


def test_page_and_letter(capsys):
    assert output(capsys, "run", "E-2027-005") == (
        OUT / "page_005.txt").read_text("utf-8")
    assert output(capsys, "run", "E-2027-007").endswith(
        (OUT / "letter_007.txt").read_text("utf-8"))


def test_errors_are_one_clear_line(capsys):
    for args in (["run", "E-2027-999"], ["run", "../x"], ["run"]):
        with pytest.raises(SystemExit):
            main(args)
        assert "Traceback" not in capsys.readouterr().err
