from pathlib import Path

import pytest

from checkpoint_demo import demo
from checkpoint_job import (Checkpoint, MailService, digest, make_steps,
                            run_job)

PAGES = ["a", "ü", "c"]


class Crash(Exception):
    pass


def test_demo_output_is_the_printed_one(tmp_path):
    saved = Path(__file__).with_name("out_checkpoint.txt").read_text()
    assert demo(tmp_path) == saved.strip()


@pytest.mark.parametrize("crash_before_save", range(1, 7))
def test_crash_after_each_effect_but_before_the_save(
        tmp_path, crash_before_save):
    """The worst moment: the step did its work, but it is not saved."""
    calls, mail = [], MailService()

    class Fragile(Checkpoint):
        saves = 0

        def save(self, state):
            Fragile.saves += 1
            if Fragile.saves == crash_before_save:
                raise Crash
            super().save(state)

    store = Fragile(tmp_path / "j.json")

    def model(prompt):
        calls.append(prompt)
        return prompt.lower()
    steps = make_steps("j", model, mail, lambda job, text: True, PAGES)
    with pytest.raises(Crash):
        run_job(steps, store)
    assert run_job(steps, store) == "done"
    assert len(mail.sent) == 1                   # never two mails
    extra = 1 if crash_before_save <= 4 else 0   # only one step again
    assert len(calls) == 4 + extra
    assert run_job(steps, store) == "done"       # a third run does nothing
    assert len(calls) == 4 + extra


def test_waits_without_new_model_calls(tmp_path):
    calls, mail, yes = [], MailService(), []

    def model(prompt):
        calls.append(prompt)
        return prompt
    store = Checkpoint(tmp_path / "j.json")
    steps = make_steps("j", model, mail, lambda job, text: bool(yes), PAGES)
    assert run_job(steps, store) == "waiting at approve"
    assert run_job(steps, store) == "waiting at approve"
    assert len(calls) == 4 and not mail.sent
    yes.append(1)
    assert run_job(steps, store) == "done"
    assert len(calls) == 4 and len(mail.sent) == 1


def test_empty_job(tmp_path):
    assert run_job([], Checkpoint(tmp_path / "j.json")) == "done"


def test_a_new_draft_needs_a_new_yes(tmp_path):
    """The state file is lost after the yes, so the model writes again."""
    versions, mail, yes = iter(range(99)), MailService(), set()
    store = Checkpoint(tmp_path / "j.json")
    steps = make_steps("j", lambda prompt: f"text {next(versions)}", mail,
                       lambda *key: key in yes, PAGES)
    assert run_job(steps, store) == "waiting at approve"
    yes.add(("j", digest(store.load()["draft"])))
    store.path.unlink()
    assert run_job(steps, store) == "waiting at approve"
    assert not mail.sent
    seen = store.load()["draft"]
    yes.add(("j", digest(seen)))
    assert run_job(steps, store) == "done"
    assert list(mail.sent.values()) == [seen]


def test_a_receiver_without_keys_gets_two_mails(tmp_path):
    """The limit that the text names: this design needs the key."""
    class PlainMail(MailService):
        out: list[str] = []

        def send(self, key, text):
            self.out.append(text)
            return key

    class Fragile(Checkpoint):
        saves = 0

        def save(self, state):
            Fragile.saves += 1
            if Fragile.saves == 6:
                raise Crash
            super().save(state)
    mail, store = PlainMail(), Fragile(tmp_path / "j.json")
    steps = make_steps("j", str, mail, lambda job, text: True, PAGES)
    with pytest.raises(Crash):
        run_job(steps, store)
    assert run_job(steps, store) == "done" and len(mail.out) == 2


def test_two_jobs_do_not_share_the_part_file(tmp_path):
    names = set()

    class Watch(Checkpoint):
        def save(self, state):
            super().save(state)
            names.add(self.path.name)
    for name in ("job.1", "job.2"):
        Watch(tmp_path / name).save({"id": name})
    assert {p.name for p in tmp_path.iterdir()} == {"job.1", "job.2"}
    assert Checkpoint(tmp_path / "job.1").load() == {"id": "job.1"}
