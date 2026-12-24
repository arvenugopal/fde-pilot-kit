"""Type check and run the TypeScript part from pytest."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

TS = Path(__file__).parent / "ts"
needs_packages = pytest.mark.skipif(
    not (TS / "node_modules").exists(), reason="run 'npm install' in ts/")
pytestmark = pytest.mark.skipif(
    shutil.which("node") is None, reason="Node.js is not installed")


def run(*command: str) -> str:
    done = subprocess.run(command, cwd=TS, capture_output=True, text=True,
                          timeout=120)
    assert done.returncode == 0, done.stdout + done.stderr
    return done.stdout


def passed(output: str) -> int:
    assert re.search(r"^# fail 0$", output, re.M)
    return int(re.search(r"^# pass (\d+)$", output, re.M).group(1))


def node_tests(*files: str) -> int:
    return passed(run("node", "--test", "--test-reporter=tap", *files))


def test_stream_reader_runs_without_a_build_step():
    assert node_tests("read_events.test.ts") == 4


@needs_packages
def test_types_and_react_chat():
    dist = TS / "dist"
    shutil.rmtree(dist, ignore_errors=True)
    try:
        run("npx", "tsc", "-p", ".")           # type check, then .js files
        assert node_tests("dist/chat.test.js") == 7
    finally:
        shutil.rmtree(dist, ignore_errors=True)
