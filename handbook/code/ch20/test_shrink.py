import csv
import io

import pytest

from shrink import shrink


# [region test]
def test_finds_the_two_lines_that_matter():
    lines = [f"{n};ok" for n in range(10_000)]
    lines[7_301] = '7301;"open quote'
    lines[9_120] = '9120;"another'
    calls = 0

    def fails(part: list[str]) -> bool:
        nonlocal calls
        calls += 1
        return '7301;"open quote' in part and '9120;"another' in part

    assert shrink(lines, fails) == ['7301;"open quote', '9120;"another']
    assert calls < 100
# [end test]


def test_single_line_and_no_reduction():
    assert shrink(["x"], lambda part: part == ["x"]) == ["x"]
    abc = ["a", "b", "c"]
    assert shrink(abc, lambda part: part == abc) == abc


def test_refuses_an_input_that_does_not_fail():
    with pytest.raises(AssertionError):
        shrink(["a"], lambda part: False)
    with pytest.raises(AssertionError):
        shrink([], lambda part: False)


def test_with_the_real_csv_module():
    lines = [f"{n};name;1,00" for n in range(500)]
    lines[321] = '321;"name;1,00'

    def fails(part: list[str]) -> bool:
        rows = csv.reader(io.StringIO("\n".join(part)), delimiter=";")
        return any(len(row) != 3 for row in rows)

    assert shrink(lines, fails) == ['321;"name;1,00']
