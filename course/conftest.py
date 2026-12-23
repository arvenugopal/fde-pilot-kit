"""Shared helpers for the course checks.

Each module keeps its work in `exercise/`. The checks import from there by path, so module folder
names can stay readable (01-the-fde-role) without being Python packages.
"""

from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

import pytest
import yaml

COURSE = Path(__file__).resolve().parent
ROOT = COURSE.parent
DEMO = ROOT / "examples" / "hr-policy-assistant"


def load_module(module_dir: Path, name: str):
    """Import exercise/<name>.py from a module folder."""
    path = module_dir / "exercise" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(
        f"exercise_{module_dir.name.replace('-', '_')}_{name}", path
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_yaml(path: Path):
    data = yaml.safe_load(path.read_text())
    if data is None or (isinstance(data, dict) and data.get("todo")):
        pytest.fail(f"{path.relative_to(ROOT)} is still the starter file; fill it in first")
    return data


@pytest.fixture
def demo_copy(tmp_path):
    """A throwaway copy of the worked demo, so exercises never change the real one."""
    dst = tmp_path / "hr-policy-assistant"
    shutil.copytree(DEMO, dst, ignore=shutil.ignore_patterns("reports", "handover", ".fde"))
    return dst
