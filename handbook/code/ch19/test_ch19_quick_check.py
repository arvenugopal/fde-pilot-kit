import ch19_quick_check


def test_quick_check(capsys):
    ch19_quick_check.run_checks()
    out = capsys.readouterr().out
    assert "FAIL" not in out and out.count("ok") == 3
    ch19_quick_check.check("bad", 1, 2)
    assert "FAIL bad got 1, want 2" in capsys.readouterr().out
