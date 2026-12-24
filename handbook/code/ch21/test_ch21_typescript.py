"""Run the TypeScript tests with Node and check the types with tsc."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

TS = Path(__file__).parent / "ts"


@pytest.mark.skipif(shutil.which("node") is None, reason="no Node.js")
def test_node():
    done = subprocess.run(
        ["node", "--test", "--test-reporter=tap", "sse_response.test.ts"],
        cwd=TS, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stdout + done.stderr
    assert re.search(r"^# pass 3$", done.stdout, re.M)


@pytest.mark.skipif(shutil.which("tsc") is None, reason="no TypeScript")
def test_types():
    done = subprocess.run(
        ["tsc", "--noEmit", "--strict", "--target", "es2023", "--module",
         "nodenext", "--moduleResolution", "nodenext", "--types", "",
         "--lib", "es2023,dom,dom.iterable", "sse_response.ts"],
        cwd=TS, capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stdout + done.stderr
