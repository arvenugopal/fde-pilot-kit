import json

from fdekit.guardrails.audit import AuditLog, verify


def test_chain_verifies_and_survives_reopen(tmp_path):
    p = tmp_path / "audit.jsonl"
    log = AuditLog(p)
    log.write("docqa", user="u1", request="q1")
    log.write("docqa", user="u2", request="q2")
    AuditLog(p).write("docqa", user="u3", request="q3")  # a restart continues the chain
    ok, n, _ = verify(p)
    assert ok and n == 3


def test_edit_is_detected(tmp_path):
    p = tmp_path / "audit.jsonl"
    log = AuditLog(p)
    for i in range(3):
        log.write("docqa", request=f"q{i}")
    lines = p.read_text().splitlines()
    rec = json.loads(lines[1])
    rec["request"] = "edited"
    lines[1] = json.dumps(rec)
    p.write_text("\n".join(lines) + "\n")
    ok, n, msg = verify(p)
    assert not ok and n == 2 and "changed" in msg


def test_deleted_line_is_detected(tmp_path):
    p = tmp_path / "audit.jsonl"
    log = AuditLog(p)
    for i in range(3):
        log.write("docqa", request=f"q{i}")
    lines = p.read_text().splitlines()
    p.write_text("\n".join([lines[0], lines[2]]) + "\n")
    ok, _, msg = verify(p)
    assert not ok and "chain broken" in msg


def test_stdout_and_disabled(capsys):
    AuditLog("stdout").write("docqa", request="hello")
    assert '"event": "docqa"' in capsys.readouterr().out
    assert AuditLog("").write("docqa") == {}
