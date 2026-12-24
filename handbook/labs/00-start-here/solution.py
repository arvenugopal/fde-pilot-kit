"""Lab: check that your laptop has the tools the labs use.

Run the demo (same output on every machine):
    python3 handbook/labs/00-start-here/solution.py
Check your own machine:
    python3 handbook/labs/00-start-here/solution.py --real
"""

import platform
import re
import shutil
import sys

# [region tools]
# name, commands to look for, required?
TOOLS = [
    ("python", ("python3", "python"), True),
    ("git", ("git",), True),
    ("pip", ("pip3", "pip"), True),
    ("ollama", ("ollama",), False),
    ("terraform", ("terraform",), False),
    ("docker", ("docker", "podman"), False),
    ("kubectl", ("kubectl",), False),
]
MIN_PYTHON = (3, 10)
# [end tools]


# [region version]
def parse_version(text):
    """Find the first version number in a line of text.

    "Python 3.12.4" -> (3, 12, 4); "git version 2.45.1" -> (2, 45, 1)
    """
    match = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text)
    if not match:
        raise ValueError(f"no version number in {text!r}")
    return tuple(int(part) for part in match.groups() if part is not None)


def meets(found, minimum):
    """True when version `found` is the same as or newer than `minimum`."""
    width = max(len(found), len(minimum))
    found = tuple(found) + (0,) * (width - len(found))
    minimum = tuple(minimum) + (0,) * (width - len(minimum))
    return found >= minimum
# [end version]


# [region check]
def check_tools(which=shutil.which):
    """Look for each tool. `which` returns a path or None.

    We pass `which` in, so a test can use a fake machine.
    """
    report = {}
    for name, commands, required in TOOLS:
        path = None
        for command in commands:
            path = which(command)
            if path:
                break
        report[name] = {
            "found": path is not None,
            "path": path,
            "required": required,
        }
    return report
# [end check]


def all_required_found(report):
    """True when no required tool is missing."""
    return all(r["found"] for r in report.values() if r["required"])


def format_table(report):
    lines = [f"{'tool':<10} {'needed':<9} {'status':<8} path"]
    for name, r in report.items():
        need = "required" if r["required"] else "optional"
        status = "found" if r["found"] else "MISSING"
        lines.append(f"{name:<10} {need:<9} {status:<8} {r['path'] or '-'}")
    return "\n".join(lines)


def fake_which(command):
    """A pretend laptop with Python, git and pip, and nothing else."""
    known = {"python3": "/usr/bin/python3", "git": "/usr/bin/git",
             "pip3": "/usr/bin/pip3"}
    return known.get(command)


def main(argv):
    real = "--real" in argv
    if real:
        report = check_tools()
        version = parse_version(platform.python_version())
        print(f"Python running this script: {platform.python_version()}")
        if not meets(version, MIN_PYTHON):
            print("Python is too old. The labs need 3.10 or newer.")
    else:
        report = check_tools(which=fake_which)
        print("Demo on a pretend laptop (add --real to check yours)")
    print(format_table(report))
    if all_required_found(report):
        print("Result: ready for the labs")
        return 0
    print("Result: install the MISSING required tools first")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
