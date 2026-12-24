"""Shared pytest helper for the labs.

Each lab folder has starter.py (your exercise) and solution.py (the worked answer).
Tests use the `lab` fixture. It loads starter.py, or solution.py when LAB=solution.

    python3 -m pytest handbook/labs/10a-lora            # check your own work
    LAB=solution python3 -m pytest handbook/labs/10a-lora   # check the worked answer
"""

import importlib.util
import os
import sys
from pathlib import Path

import pytest


def load_lab(folder, which=None):
    folder = Path(folder).resolve()
    which = which or os.environ.get("LAB", "starter")
    path = folder / f"{which}.py"
    if not path.exists():
        raise FileNotFoundError(f"{path} not found")
    name = "lab_" + "".join(c if c.isalnum() else "_" for c in folder.name) + "_" + which
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    sys.path.insert(0, str(folder))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(folder))
    return module


@pytest.fixture
def lab(request):
    return load_lab(Path(str(request.fspath)).parent)
