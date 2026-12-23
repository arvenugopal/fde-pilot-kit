"""Keep the course in shape on main, where the exercises are still empty."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

COURSE = Path(__file__).resolve().parents[1] / "course"
MODULES = sorted(p for p in COURSE.glob("[0-9][0-9]-*") if p.is_dir())


def test_ten_modules_listed_in_the_course_readme():
    assert len(MODULES) == 10
    index = (COURSE / "README.md").read_text()
    for m in MODULES:
        assert f"({m.name}/README.md)" in index


@pytest.mark.parametrize("module", MODULES, ids=lambda m: m.name)
def test_module_has_reading_exercise_challenge_and_checks(module):
    text = (module / "README.md").read_text()
    for heading in ("## Reading", "## Exercise"):
        assert heading in text
    assert re.search(r"^## (Challenge|Capstone)", text, re.M)
    assert any((module / "exercise").iterdir())
    assert list((module / "checks").glob("test_*.py"))


def test_checks_collect():
    out = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", str(COURSE)],
        capture_output=True,
        text=True,
        cwd=COURSE.parent,
    )
    assert out.returncode == 0, out.stdout[-2000:]


def test_learn_list(capsys):
    from fdekit.cli import main

    assert main(["learn", "list"]) == 0
    assert "Evals that mean something" in capsys.readouterr().out
