import pytest
from calc_project import SAMPLE, results


def test_numbers_in_the_text() -> None:
    r = results()
    assert sum(SAMPLE.values()) == 200
    assert r["hours before"] == 280
    assert r["full-time people"] == 8
    assert (r["share with serial"], r["share without serial"],
            r["share other"]) == (0.55, 0.30, 0.15)
    assert r["share in scope"] == 0.66
    assert r["in scope per week"] == pytest.approx(792)
    assert r["hours saved"] == pytest.approx(67.3, abs=0.05)
    assert r["hours saved at 38% use"] == pytest.approx(30.1, abs=0.05)
    assert r["share of all hours"] == pytest.approx(0.24, abs=0.005)
    assert r["average in scope"] == pytest.approx(8.9)
    assert r["first version"] == 0.68
    assert r["first version wrong"] == 48
    assert r["second version"] == 0.86
    assert r["top three"] == pytest.approx(0.947, abs=0.001)
    assert (r["shown"], r["shown right"], r["shown wrong"]) == (132, 125, 7)
    assert r["right when shown"] == pytest.approx(0.947, abs=0.001)
