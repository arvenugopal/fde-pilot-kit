"""A long job that can crash, wait for a person, and go on."""
import hashlib
import json
import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

# [region store]
State = dict[str, Any]


class Checkpoint:
    """One JSON file per job. A crash never leaves half a file."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> State:
        if not self.path.exists():
            return {}
        return json.loads(self.path.read_text(encoding="utf-8"))

    def save(self, state: State) -> None:
        part = self.path.with_name(self.path.name + ".part")
        with part.open("w", encoding="utf-8") as file:
            json.dump(state, file, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())     # really on the disk
        os.replace(part, self.path)     # swaps the files in one step
# [end store]


# [region runner]
class WaitForPerson(Exception):
    """The step needs a decision. Stop now and go on later."""


Step = Callable[[State], Any]           # reads old results, gives its own


def run_job(steps: list[tuple[str, Step]], store: Checkpoint) -> str:
    state = store.load()
    for name, step in steps:
        if name in state:
            continue                    # finished in an earlier run
        try:
            result = step(state)
        except WaitForPerson:
            return f"waiting at {name}"
        state[name] = result
        store.save(state)
    return "done"
# [end runner]


# [region mail]
class MailService:
    """The receiver must know the key. Then a repeat does no harm."""

    def __init__(self) -> None:
        self.sent: dict[str, str] = {}

    def send(self, key: str, text: str) -> str:
        self.sent.setdefault(key, text)
        return key
# [end mail]


# [region job]
def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def make_steps(job_id: str, model: Callable[[str], str],
               mail: MailService, approved: Callable[[str, str], bool],
               pages: list[str]) -> list[tuple[str, Step]]:
    def notes(page: str) -> Step:
        return lambda state: model("Notes: " + page)

    def draft(state: State) -> str:
        count = len(pages)
        return model("Draft: " + " | ".join(
            state[f"p{i}"] for i in range(count)))

    def approve(state: State) -> bool:
        # The yes is for this text. A new draft needs a new yes.
        if not approved(job_id, digest(state["draft"])):
            raise WaitForPerson
        return True

    def send(state: State) -> str:
        return mail.send(f"{job_id}:send", state["draft"])

    steps: list[tuple[str, Step]] = [
        (f"p{i}", notes(page)) for i, page in enumerate(pages)]
    return steps + [("draft", draft), ("approve", approve), ("send", send)]
# [end job]
