import math
import subprocess
import sys

import pandas as pd
import pytest

from capacity import analyse, load, make_csv
from pgtools import HERE


def test_problems_are_counted():
    _, found = load(make_csv())
    assert found == {"duplicate rows": 24, "hours not in the file": 6,
                     "empty readings": 2, "used > capacity": 0}


def test_header_only_and_two_days():
    with pytest.raises(ValueError, match="no data rows"):
        load("at,region,used,capacity\n")
    short = pd.DataFrame({
        "at": pd.date_range("2026-01-01", periods=48, freq="h"),
        "region": "x", "used": 50.0, "capacity": 100})
    row = analyse(short).iloc[0]
    assert math.isnan(row["days_to_limit"])     # not "never"


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_finds_the_planted_story(seed):
    got = analyse(load(make_csv(seed))[0]).set_index("region")
    assert got.loc["ap-1", "days_to_limit"] == 0
    assert got.loc["ap-1", "hours_over_limit"] >= 54
    assert 17 <= got.loc["eu-1", "days_to_limit"] <= 25
    assert got.loc["us-1", "days_to_limit"] == math.inf
    assert got["mean_%"].idxmax() == "us-1"


def test_slope_by_hand():
    at = pd.date_range("2026-01-01", periods=5, freq="D")
    df = pd.DataFrame({"at": at, "region": "x",
                       "used": [50, 51, 52, 53, 54], "capacity": 100})
    row = analyse(df).iloc[0]
    assert row["points_per_day"] == 1.0
    assert row["days_to_limit"] == 36          # (90 - 54) / 1


def test_printed_output_is_current():
    out = subprocess.run([sys.executable, "capacity.py"], cwd=HERE,
                         capture_output=True, text=True, check=True)
    assert out.stdout == (HERE / "out_capacity.txt").read_text()
