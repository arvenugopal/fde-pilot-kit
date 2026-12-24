"""Tests for the Kubernetes lab: real manifests pass, bad ones fail."""

import copy
from pathlib import Path

import pytest
import yaml

HERE = Path(__file__).resolve().parent
BASE = HERE / "k8s" / "base"
OVERLAYS = HERE / "k8s" / "overlays"


def base_docs():
    docs = []
    for path in sorted(BASE.glob("*.yaml")):
        if path.name == "kustomization.yaml":
            continue
        with open(path) as fh:
            docs += [d for d in yaml.safe_load_all(fh) if d]
    return docs


def rules(found):
    return sorted({f["rule"] for f in found})


def deployment(docs):
    return next(d for d in docs if d["kind"] == "Deployment")


def test_real_manifests_have_zero_findings(lab):
    assert lab.check_manifest(base_docs()) == []


def test_bad_sample_finds_every_rule(lab):
    with open(HERE / "samples" / "bad-deployment.yaml") as fh:
        docs = [d for d in yaml.safe_load_all(fh) if d]
    found = lab.check_manifest(docs)
    assert rules(found) == [f"K00{i}" for i in range(1, 9)]


def test_missing_pdb_is_found(lab):
    docs = [d for d in base_docs() if d["kind"] != "PodDisruptionBudget"]
    assert rules(lab.check_manifest(docs)) == ["K008"]


def test_pdb_in_other_namespace_does_not_count(lab):
    docs = base_docs()
    pdb = next(d for d in docs if d["kind"] == "PodDisruptionBudget")
    pdb["metadata"]["namespace"] = "other"
    assert rules(lab.check_manifest(docs)) == ["K008"]


def test_one_replica_is_found(lab):
    docs = base_docs()
    deployment(docs)["spec"]["replicas"] = 1
    assert rules(lab.check_manifest(docs)) == ["K007"]


def test_container_can_override_pod_non_root(lab):
    docs = base_docs()
    c = deployment(docs)["spec"]["template"]["spec"]["containers"][0]
    c["securityContext"]["runAsNonRoot"] = False
    assert rules(lab.check_manifest(docs)) == ["K003"]


@pytest.mark.parametrize("field,rule", [
    ("livenessProbe", "K001"), ("readinessProbe", "K001"),
    ("resources", "K002"),
])
def test_removing_a_field_is_found(lab, field, rule):
    docs = base_docs()
    c = deployment(docs)["spec"]["template"]["spec"]["containers"][0]
    del c[field]
    assert rules(lab.check_manifest(docs)) == [rule]


@pytest.mark.parametrize("image,ok", [
    ("policy-assistant:0.1.0", True),
    ("fra.ocir.io/ns/policy-assistant@sha256:" + "b" * 64, True),
    ("policy-assistant", False),
    ("pilotregistry.azurecr.io/policy-assistant:latest", False),
])
def test_image_tags(lab, image, ok):
    docs = copy.deepcopy(base_docs())
    c = deployment(docs)["spec"]["template"]["spec"]["containers"][0]
    c["image"] = image
    assert (lab.check_manifest(docs) == []) is ok


# ---- structure checks that do not depend on your code ----

def test_base_kustomization_lists_every_file():
    k = yaml.safe_load((BASE / "kustomization.yaml").read_text())
    files = {p.name for p in BASE.glob("*.yaml")} - {"kustomization.yaml"}
    assert set(k["resources"]) == files


def test_default_deny_and_dns_allow_exist():
    pols = [d for d in base_docs() if d["kind"] == "NetworkPolicy"]
    deny = [p for p in pols if p["spec"]["podSelector"] == {}]
    assert deny and set(deny[0]["spec"]["policyTypes"]) == {"Ingress",
                                                            "Egress"}
    dns = [p for p in pols if "egress" in p["spec"]]
    ports = {pt["port"] for p in dns for e in p["spec"]["egress"]
             for pt in e["ports"]}
    assert ports == {53}


def test_hpa_min_matches_replicas():
    docs = base_docs()
    hpa = next(d for d in docs if d["kind"] == "HorizontalPodAutoscaler")
    assert hpa["spec"]["minReplicas"] >= deployment(docs)["spec"]["replicas"]


@pytest.mark.parametrize("cloud", ["eks", "gke", "aks", "oke"])
def test_overlays_point_at_base_and_set_an_image(cloud):
    k = yaml.safe_load((OVERLAYS / cloud / "kustomization.yaml").read_text())
    assert k["resources"] == ["../../base"]
    assert k["images"][0]["name"] == "policy-assistant"
    assert k["images"][0]["newTag"] != "latest"
    for patch in k.get("patches", []):
        assert yaml.safe_load(patch["patch"])["metadata"]["name"] \
            == "policy-assistant"


def test_aks_overlay_sets_the_workload_identity_label():
    k = yaml.safe_load((OVERLAYS / "aks" / "kustomization.yaml").read_text())
    patched = [yaml.safe_load(p["patch"]) for p in k["patches"]]
    dep = next(p for p in patched if p["kind"] == "Deployment")
    labels = dep["spec"]["template"]["metadata"]["labels"]
    assert labels["azure.workload.identity/use"] == "true"
