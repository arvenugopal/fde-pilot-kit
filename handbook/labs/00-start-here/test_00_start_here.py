"""Tests for the setup checker. They never look at your real machine."""

import pytest


def test_parse_version_python(lab):
    assert lab.parse_version("Python 3.12.4") == (3, 12, 4)


def test_parse_version_other_tools(lab):
    assert lab.parse_version("git version 2.45.1") == (2, 45, 1)
    assert lab.parse_version("Terraform v1.13.4") == (1, 13, 4)
    assert lab.parse_version("pip 24.0 from /usr/lib/python3") == (24, 0)


def test_parse_version_without_number(lab):
    with pytest.raises(ValueError):
        lab.parse_version("command not found")


def test_meets(lab):
    assert lab.meets((3, 12, 4), (3, 10))
    assert lab.meets((3, 10), (3, 10, 0))
    assert not lab.meets((3, 9, 18), (3, 10))
    assert not lab.meets((2, 7), (3,))


def fake(paths):
    return lambda command: paths.get(command)


def test_check_tools_all_names(lab):
    report = lab.check_tools(which=fake({}))
    assert set(report) == {"python", "git", "pip", "ollama", "terraform",
                           "docker", "kubectl"}


def test_check_tools_required_flags(lab):
    report = lab.check_tools(which=fake({}))
    required = {name for name, r in report.items() if r["required"]}
    assert required == {"python", "git", "pip"}
    assert all(not r["found"] for r in report.values())


def test_check_tools_finds_second_name(lab):
    report = lab.check_tools(which=fake({"python": "/opt/py/python",
                                         "podman": "/usr/bin/podman"}))
    assert report["python"] == {"found": True, "path": "/opt/py/python",
                                "required": True}
    assert report["docker"]["found"] is True
    assert report["docker"]["path"] == "/usr/bin/podman"


def test_ready_only_when_required_found(lab):
    almost = fake({"python3": "/p", "git": "/g"})
    assert not lab.all_required_found(lab.check_tools(which=almost))
    ready = fake({"python3": "/p", "git": "/g", "pip": "/pip"})
    assert lab.all_required_found(lab.check_tools(which=ready))
