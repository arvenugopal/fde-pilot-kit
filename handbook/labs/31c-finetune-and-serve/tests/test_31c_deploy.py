"""Lab 6: the Dockerfile and Kubernetes files follow the rules.

Docker and kubectl are not needed. We read the files as text and YAML.
"""

from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent.parent


def docs():
    out = []
    for f in sorted((HERE / "k8s").glob("*.yaml")):
        out += [d for d in yaml.safe_load_all(f.read_text()) if d]
    return out


def deployment():
    return next(d for d in docs() if d["kind"] == "Deployment")


def test_dockerfile_is_multi_stage_and_non_root():
    text = (HERE / "Dockerfile").read_text()
    assert text.count("FROM ") >= 2
    assert "USER 10001" in text
    assert ":latest" not in text


def test_container_has_probes_and_limits():
    c = deployment()["spec"]["template"]["spec"]["containers"][0]
    assert c["livenessProbe"]["httpGet"]["path"] == "/healthz"
    assert c["readinessProbe"]["httpGet"]["path"] == "/readyz"
    assert c["resources"]["limits"]["memory"]
    assert c["resources"]["requests"]["cpu"]


def test_security_context_is_locked_down():
    spec = deployment()["spec"]["template"]["spec"]
    c = spec["containers"][0]["securityContext"]
    assert spec["securityContext"]["runAsNonRoot"] is True
    assert c["readOnlyRootFilesystem"] is True
    assert c["allowPrivilegeEscalation"] is False
    assert c["capabilities"]["drop"] == ["ALL"]


def test_api_key_hash_comes_from_a_secret():
    c = deployment()["spec"]["template"]["spec"]["containers"][0]
    env = {e["name"]: e for e in c["env"]}
    ref = env["TICKET_API_KEY_SHA256"]["valueFrom"]["secretKeyRef"]
    assert ref["name"]


def test_every_kind_we_need_is_there():
    kinds = {d["kind"] for d in docs()}
    assert {"Deployment", "Service", "ConfigMap",
            "PodDisruptionBudget", "NetworkPolicy"} <= kinds
