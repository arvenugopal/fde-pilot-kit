import re
import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.skipif(shutil.which("git") is None, reason="needs git")
def test_bisect_finds_commit_42_with_6_checks():
    script = Path(__file__).parent / "bisect_demo.sh"
    done = subprocess.run(["sh", str(script)], capture_output=True,
                          text=True, timeout=60)
    assert "is the first bad commit" in done.stdout
    last = done.stdout.split("is the first bad commit")[1]
    assert "change number 42" in last
    assert len(re.findall(r"running 'python3'", done.stdout)) == 6
