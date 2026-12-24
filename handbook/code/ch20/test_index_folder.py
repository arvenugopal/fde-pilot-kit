import json
import subprocess
import sys
from pathlib import Path

import pytest

import index_folder
from index_folder import (Entity, ModelExtractor, RuleExtractor,
                          check_answer, main, write_json)


# [region test]
class FakeModel:
    """Returns prepared answers and counts the calls."""

    def __init__(self, *answers: str) -> None:
        self.answers, self.prompts = list(answers), []

    def __call__(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.answers.pop(0)


ANNA = '[{"kind": "person", "text": "Anna Weber"}]'


def test_only_new_and_changed_files_cost_a_model_call(tmp_path):
    folder, out = tmp_path / "docs", tmp_path / "index.json"
    folder.mkdir()
    (folder / "a.txt").write_text("Anna Weber signs.")
    (folder / "b.txt").write_text("Anna\nWeber pays.")
    model = FakeModel(ANNA, ANNA, "[]")
    run = [str(folder), "--out", str(out)]
    assert main(run, ModelExtractor(model, "v1")) == 0
    assert main(run, ModelExtractor(model, "v1")) == 0
    assert len(model.prompts) == 2                   # second run was free
    (folder / "b.txt").rename(folder / "c.txt")      # a new name is free
    (folder / "a.txt").write_text("Nobody signs.")
    main(run, ModelExtractor(model, "v1"))
    assert len(model.prompts) == 3
    files = json.loads(out.read_text())["files"]
    assert files["c.txt"]["entities"][0]["text"] == "Anna Weber"
    assert files["a.txt"]["entities"] == [] and "b.txt" not in files


def test_bad_json_gets_a_second_try():
    model = FakeModel("Sure! Here is the JSON:", ANNA)
    found = ModelExtractor(model, "v1").extract("Anna Weber")
    assert found == [Entity("person", "Anna Weber")]
    assert "not usable" in model.prompts[1]


def test_invented_entities_are_dropped():
    answer = json.dumps([{"kind": "person", "text": "Anna Weber"},
                         {"kind": "company", "text": "Invented GmbH"}])
    assert check_answer(answer, "Contract with Anna  Weber") == [
        Entity("person", "Anna Weber")]


def test_one_broken_file_does_not_stop_the_others(tmp_path, capsys):
    (tmp_path / "good.txt").write_text("On 01.02.2026, mail a@b.de")
    (tmp_path / "bad.txt").write_bytes(b"\xff\xfe\xfa")
    (tmp_path / "photo.jpg").write_bytes(b"not read at all")
    assert main([str(tmp_path), "--out", str(tmp_path / "i.json")]) == 1
    assert "error in bad.txt: UnicodeDecodeError" in capsys.readouterr().err
    index = json.loads((tmp_path / "i.json").read_text())
    assert len(index["files"]["good.txt"]["entities"]) == 2
# [end test]


@pytest.mark.parametrize("answer", [
    "", "{}", "null", '"x"', "[1]", '[{"kind": "animal", "text": "cat"}]',
    '[{"kind": "person"}]', '[{"kind": "person", "text": 5}]',
    '[{"kind": ["person"], "text": "x"}]'])
def test_wrong_form_is_a_value_error(answer):
    with pytest.raises(ValueError):
        check_answer(answer, "cat x")


def test_gives_up_after_two_bad_answers():
    with pytest.raises(ValueError, match="after 2 tries: Expecting"):
        ModelExtractor(FakeModel("no", "no"), "v1").extract("x")


def test_new_version_reads_everything_again(tmp_path):
    folder = tmp_path / "docs"
    folder.mkdir()
    (folder / "a.txt").write_text("Anna Weber")
    model = FakeModel(ANNA, ANNA)
    run = [str(folder), "--out", str(tmp_path / "i.json")]
    main(run, ModelExtractor(model, "v1"))
    main(run, ModelExtractor(model, "v2"))
    assert len(model.prompts) == 2


def test_failed_file_is_tried_again_next_time(tmp_path):
    folder, out = tmp_path / "docs", tmp_path / "i.json"
    folder.mkdir()
    (folder / "a.txt").write_text("Anna Weber")
    run = [str(folder), "--out", str(out)]
    assert main(run, ModelExtractor(FakeModel("no", "no"), "v1")) == 1
    assert main(run, ModelExtractor(FakeModel(ANNA), "v1")) == 0
    assert json.loads(out.read_text())["errors"] == {}


def test_crash_while_writing_keeps_the_old_index(tmp_path, monkeypatch):
    out = tmp_path / "i.json"
    write_json(out, {"old": 1})

    def crash(*_):
        raise OSError("disk is full")
    monkeypatch.setattr(index_folder.os, "replace", crash)
    with pytest.raises(OSError):
        write_json(out, {"new": 1})
    assert json.loads(out.read_text()) == {"old": 1}


@pytest.mark.parametrize("damaged", [
    '{"files": {"a.txt": {"key": "1", "enti', "[]", "", "null", "5",
    '{"files": {"a.txt": {}}}', '{"files": []}', '{"files": {"a": 1}}'])
def test_damaged_old_index_does_not_stop_the_run(tmp_path, capsys, damaged):
    (tmp_path / "a.txt").write_text("2026-02-01")
    out = tmp_path / "i.json"
    out.write_text(damaged)
    assert main([str(tmp_path), "--out", str(out)]) == 0
    assert "damaged" in capsys.readouterr().err
    assert json.loads(out.read_text())["files"]["a.txt"]["entities"]


def test_links_are_not_read_and_out_must_be_json(tmp_path):
    folder = tmp_path / "docs"
    folder.mkdir()
    (tmp_path / "secret.txt").write_text("2026-02-01")
    (folder / "link.txt").symlink_to(tmp_path / "secret.txt")
    out = tmp_path / "i.json"
    assert main([str(folder), "--out", str(out)]) == 0
    assert json.loads(out.read_text())["files"] == {}
    with pytest.raises(SystemExit):
        main([str(folder), "--out", str(folder / "index.txt")])


def test_empty_folder_and_wrong_folder(tmp_path, capsys):
    out = str(tmp_path / "i.json")
    empty = tmp_path / "empty"
    empty.mkdir()
    assert main([str(empty), "--out", out]) == 0
    with pytest.raises(SystemExit) as stop:
        main([str(tmp_path / "missing")])
    assert stop.value.code == 2


def test_rules():
    text = "Mail: jörg.x@bau-ag.co.uk, jörg.x@bau-ag.co.uk. 2026-02-01."
    assert RuleExtractor().extract(text) == [
        Entity("email", "jörg.x@bau-ag.co.uk"), Entity("date", "2026-02-01")]


def test_pdf(tmp_path):
    pytest.importorskip("pypdf")
    weasyprint = pytest.importorskip("weasyprint")
    folder = tmp_path / "docs"
    folder.mkdir()
    weasyprint.HTML(string="<p>Date: 24.12.2026, a@b.de").write_pdf(
        folder / "one.PDF")
    weasyprint.HTML(string="<p>").write_pdf(folder / "scan.pdf")
    out = tmp_path / "i.json"
    assert main([str(folder), "--out", str(out)]) == 1
    index = json.loads(out.read_text())
    assert {"kind": "date", "text": "24.12.2026"} in index["files"][
        "one.PDF"]["entities"]
    assert "maybe a scan" in index["errors"]["scan.pdf"]


def test_as_a_real_command(tmp_path):
    (tmp_path / "a.txt").write_text("2026-02-01")
    script = Path(index_folder.__file__)
    done = subprocess.run(
        [sys.executable, str(script), str(tmp_path), "--out",
         str(tmp_path / "i.json")], capture_output=True, text=True)
    assert done.returncode == 0 and done.stdout == "1 files, 0 errors\n"
