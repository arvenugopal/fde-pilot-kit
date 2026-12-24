"""Starter: your exercise. solution.py has the answer.

Lab: check that your laptop has the tools the labs use.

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
    # TODO: use re.search to find digits.digits(.digits) and return a tuple of
    # ints. Raise ValueError when there is no number.
    raise NotImplementedError(
        "TODO parse_version: return a tuple like (3, 12, 4)")


def meets(found, minimum):
    """True when version `found` is the same as or newer than `minimum`."""
    # TODO: pad both tuples with zeros to the same length, then compare them
    # with >=.
    raise NotImplementedError(
        "TODO meets: pad with zeros, then compare")
# [end version]


# [region check]
def check_tools(which=shutil.which):
    """Look for each tool. `which` returns a path or None.

    We pass `which` in, so a test can use a fake machine.
    """
    # TODO: for each (name, commands, required) in TOOLS, call which(command)
    # until one gives a path. Return {name: {"found": bool, "path": path,
    # "required": required}}.
    raise NotImplementedError(
        "TODO check_tools: loop over TOOLS and call which()")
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
