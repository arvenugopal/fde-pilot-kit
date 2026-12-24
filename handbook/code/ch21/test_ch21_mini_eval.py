import subprocess
import sys
from pathlib import Path

from mini_eval import Case, by_tag, contains, run_eval, worse

HERE = Path(__file__).parent


def test_printed_output():
    out = subprocess.run([sys.executable, "eval_demo.py"], cwd=HERE,
                         capture_output=True, text=True).stdout
    assert out == (HERE / "out_eval.txt").read_text()


def test_crash_counts_as_failed_and_the_rest_still_runs(capsys):
    def system(question):
        if question == "bad":
            raise TimeoutError("slow")
        return "GRÖSSE 5"
    cases = [Case("a", "bad", contains("x")),
             Case("b", "ok", contains("größe"), "de")]
    rates = run_eval(system, cases)
    assert rates == {"a": 0.0, "b": 1.0}
    assert "TimeoutError" in capsys.readouterr().out
    assert by_tag(rates, cases) == {"all": 0.0, "de": 1.0}


def test_empty_and_missing():
    assert run_eval(str, []) == {} and by_tag({}, []) == {}
    assert worse({"a": 1.0, "b": 0.5}, {"b": 0.5}) == ["a"]
    assert worse({}, {"a": 0.0}) == []


def test_one_lost_trial_of_three_does_not_block():
    assert worse({"a": 1.0}, {"a": 2 / 3}) == []
    assert worse({"a": 1.0}, {"a": 1 / 3}) == ["a"]
    assert worse({"a": 1.0}, {"a": 2 / 3}, noise=0) == ["a"]
