"""Test helpers for Track 4.

Other tracks also have a service/ folder. To keep them apart in one
pytest run, we load ours under the unique name track31d_service.
Your own code still says `from service.app import create_app`.
"""

import hashlib
import importlib.util
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
NAME = "track31d_service"

if NAME not in sys.modules:
    _spec = importlib.util.spec_from_file_location(
        NAME, HERE / "service" / "__init__.py",
        submodule_search_locations=[str(HERE / "service")])
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules[NAME] = _mod
    _spec.loader.exec_module(_mod)

ADMIN_KEY = "gw-admin-demo"           # invented, lab only


@pytest.fixture
def env():
    return {"GATEWAY_ADMIN_KEY_SHA256":
            hashlib.sha256(ADMIN_KEY.encode()).hexdigest(),
            "GATEWAY_LOG_LEVEL": "ERROR"}


@pytest.fixture
def clock():
    from track31d_service.clock import FakeClock
    return FakeClock()


@pytest.fixture
def gateway(env, clock):
    from track31d_service.app import Gateway
    from track31d_service.config import Settings
    return Gateway(Settings.from_env(env), clock=clock, trace_seed=7)


@pytest.fixture
def client(gateway):
    from fastapi.testclient import TestClient
    from track31d_service.app import create_app
    return TestClient(create_app(gateway.s, gateway))
