"""Load the service package as `agent_service` for the tests.

The RAG track also has a folder called service/. A unique name stops
the two from mixing when pytest runs every lab in one session.
"""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def _load(alias: str) -> None:
    if alias in sys.modules:
        return
    init = HERE / "service" / "__init__.py"
    spec = importlib.util.spec_from_file_location(
        alias, init, submodule_search_locations=[str(init.parent)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[alias] = module
    spec.loader.exec_module(module)


_load("agent_service")

sys.path.insert(0, str(HERE / "tests"))
from keys_31b import KEYS  # noqa: E402


@pytest.fixture
def env(tmp_path):
    return {"AGENT_API_KEYS": json.dumps(KEYS),
            "AGENT_AUDIT_PATH": str(tmp_path / "audit.jsonl")}
