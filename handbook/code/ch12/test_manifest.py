"""Checks the links between the parts. It does not replace a cluster."""
from pathlib import Path

import yaml

TEXT = Path(__file__).with_name("assistant.yaml").read_text()
DEPLOYMENT, SERVICE, HPA = yaml.safe_load_all(TEXT)
POD = DEPLOYMENT["spec"]["template"]
CONTAINER = POD["spec"]["containers"][0]


def test_labels_match():
    labels = POD["metadata"]["labels"].items()
    assert DEPLOYMENT["spec"]["selector"]["matchLabels"].items() <= labels
    assert SERVICE["spec"]["selector"].items() <= labels


def test_ports_match():
    names = {port["name"] for port in CONTAINER["ports"]}
    assert {port["targetPort"] for port in SERVICE["spec"]["ports"]} <= names
    for probe in ("startupProbe", "readinessProbe", "livenessProbe"):
        assert CONTAINER[probe]["httpGet"]["port"] in names


def test_autoscaler_target_and_requests():
    target = HPA["spec"]["scaleTargetRef"]
    assert (target["kind"], target["name"]) == (
        DEPLOYMENT["kind"], DEPLOYMENT["metadata"]["name"])
    assert "cpu" in CONTAINER["resources"]["requests"]
    assert "replicas" not in DEPLOYMENT["spec"]


def test_fields_of_the_restricted_pod_security_level():
    context = CONTAINER["securityContext"]
    assert context["runAsNonRoot"] is True
    assert context["allowPrivilegeEscalation"] is False
    assert context["capabilities"]["drop"] == ["ALL"]
    assert context["seccompProfile"]["type"] == "RuntimeDefault"


def test_no_latest_tag_and_no_secret_values():
    assert not CONTAINER["image"].endswith(":latest")
    assert "env" not in CONTAINER
