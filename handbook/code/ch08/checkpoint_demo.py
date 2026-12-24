"""Kill the job twice, then approve it. Count the model calls."""
import tempfile
from pathlib import Path

from checkpoint_job import (Checkpoint, MailService, digest, make_steps,
                            run_job)


def demo(folder: Path) -> str:
    lines, calls, mail, yes = [], [], MailService(), set()
    crash_at = {2}

    def model(prompt: str) -> str:
        if len(calls) in crash_at:
            crash_at.clear()
            raise ConnectionError("server restarted")
        calls.append(prompt)
        return prompt.removeprefix("Notes: ").upper()

    store = Checkpoint(folder / "job-7.json")

    def start(label: str) -> None:
        steps = make_steps("job-7", model, mail,
                           lambda job, text: (job, text) in yes,
                           ["page a", "page b", "page c"])
        try:
            result = run_job(steps, store)
        except ConnectionError as error:
            result = f"crash ({error})"
        lines.append(f"{label}: {result}. "
                     f"Saved: {', '.join(store.load())}")
    start("run 1")
    start("run 2")
    yes.add(("job-7", digest(store.load()["draft"])))
    start("run 3, after the yes")
    lines.append(f"model calls: {len(calls)}, mails: {len(mail.sent)}")
    return "\n".join(lines)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as name:
        print(demo(Path(name)))
