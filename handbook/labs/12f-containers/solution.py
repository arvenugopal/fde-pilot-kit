"""Lab: a small Dockerfile linter (worked answer).

lint_dockerfile(text) returns a list of findings. Each finding is a dict
with a rule id, the line number and a short message. The rules:

    DF001  base image uses :latest or has no tag
    DF002  the final image runs as root (no USER, or USER root/0)
    DF003  ADD downloads a URL (use COPY, or curl with a checksum)
    DF004  a secret-looking name in ENV or ARG (*_KEY, *_TOKEN, ...)
    DF005  apt-get install without removing /var/lib/apt/lists
    DF006  no HEALTHCHECK

Run:  python3 handbook/labs/12f-containers/solution.py
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SECRET_NAME = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD|PASSWD)$")


# [region parse]
def parse_instructions(text: str) -> list[dict]:
    """Join continued lines and return one dict per instruction."""
    out, buf, start = [], "", 0
    for no, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not buf and (not line or line.startswith("#")):
            continue
        if not buf:
            start = no
        if line.endswith("\\"):
            buf += line[:-1] + " "
            continue
        buf += line
        word, _, rest = buf.partition(" ")
        out.append({"line": start, "op": word.upper(),
                    "args": rest.strip()})
        buf = ""
    return out
# [end parse]


def finding(rule: str, line: int, message: str) -> dict:
    return {"rule": rule, "line": line, "message": message}


# [region base]
def check_base_images(instructions: list[dict]) -> list[dict]:
    """DF001: every FROM must name a pinned tag (or an earlier stage)."""
    stages, found = set(), []
    for ins in instructions:
        if ins["op"] != "FROM":
            continue
        parts = ins["args"].split()
        image = [p for p in parts if not p.startswith("--")][0]
        if len(parts) >= 3 and parts[-2].upper() == "AS":
            alias = parts[-1].lower()
        else:
            alias = None
        if image.lower() in stages or image == "scratch":
            pass
        elif "@sha256:" in image:
            pass
        else:
            name = image.rsplit("/", 1)[-1]
            tag = name.split(":", 1)[1] if ":" in name else ""
            if tag in ("", "latest"):
                found.append(finding(
                    "DF001", ins["line"],
                    f"base image '{image}' is not pinned to a version"))
        if alias:
            stages.add(alias)
    return found
# [end base]


# [region user]
def check_user(instructions: list[dict]) -> list[dict]:
    """DF002: the final stage must end with a non-root USER."""
    user_of_stage, current, user = {}, None, None
    last_from = 0
    for ins in instructions:
        if ins["op"] == "FROM":
            if current:
                user_of_stage[current] = user
            parts = ins["args"].split()
            parent = [p for p in parts if not p.startswith("--")][0]
            user = user_of_stage.get(parent.lower())
            named = len(parts) >= 3 and parts[-2].upper() == "AS"
            current = parts[-1].lower() if named else None
            last_from = ins["line"]
        elif ins["op"] == "USER":
            user = ins["args"].split(":")[0].strip()
    if user is None:
        return [finding("DF002", last_from,
                        "no USER: the container runs as root")]
    if user in ("root", "0"):
        return [finding("DF002", last_from,
                        "the final USER is root")]
    return []
# [end user]


# [region secrets]
def check_secrets(instructions: list[dict]) -> list[dict]:
    """DF004: ENV and ARG values stay in the image or its history."""
    found = []
    for ins in instructions:
        if ins["op"] not in ("ENV", "ARG"):
            continue
        args = ins["args"]
        if ins["op"] == "ENV" and "=" not in args.split()[0]:
            names = [args.split()[0]]          # old form: ENV KEY value
        else:
            names = [p.split("=", 1)[0] for p in args.split()]
        for name in names:
            if SECRET_NAME.search(name.upper()):
                found.append(finding(
                    "DF004", ins["line"],
                    f"{ins['op']} {name} looks like a secret, "
                    "use a secret mount"))
    return found
# [end secrets]


def check_add_urls(instructions: list[dict]) -> list[dict]:
    """DF003: ADD with a URL fetches unchecked content at build time."""
    return [finding("DF003", i["line"],
                    "ADD downloads a URL; use COPY or a checked download")
            for i in instructions
            if i["op"] == "ADD" and re.search(r"https?://", i["args"])]


def check_apt_cleanup(instructions: list[dict]) -> list[dict]:
    """DF005: apt lists left in a layer make the image bigger."""
    found = []
    for ins in instructions:
        cmd = ins["args"]
        if ins["op"] == "RUN" and re.search(r"apt(-get)? install", cmd):
            if "rm -rf /var/lib/apt/lists" not in cmd:
                found.append(finding(
                    "DF005", ins["line"],
                    "apt install without rm -rf /var/lib/apt/lists/*"))
    return found


def check_healthcheck(instructions: list[dict]) -> list[dict]:
    """DF006: Docker needs a HEALTHCHECK to know the app is alive."""
    if any(i["op"] == "HEALTHCHECK" for i in instructions):
        return []
    return [finding("DF006", 0, "no HEALTHCHECK instruction")]


# [region lint]
def lint_dockerfile(text: str) -> list[dict]:
    ins = parse_instructions(text)
    found = (check_base_images(ins) + check_user(ins) + check_add_urls(ins)
             + check_secrets(ins) + check_apt_cleanup(ins)
             + check_healthcheck(ins))
    return sorted(found, key=lambda f: (f["line"], f["rule"]))
# [end lint]


def main(paths: list[str]) -> int:
    if not paths:
        paths = [str(HERE / "Dockerfile"),
                 str(HERE / "samples" / "bad.Dockerfile")]
    worst = 0
    for path in paths:
        found = lint_dockerfile(Path(path).read_text())
        print(f"{Path(path).name}: {len(found)} finding(s)")
        for f in found:
            print(f"  {f['rule']} line {f['line']}: {f['message']}")
        worst = max(worst, 1 if found else 0)
    return worst


if __name__ == "__main__":
    # With your own paths it exits 1 on findings, so CI can use it.
    code = main(sys.argv[1:])
    sys.exit(code if sys.argv[1:] else 0)
