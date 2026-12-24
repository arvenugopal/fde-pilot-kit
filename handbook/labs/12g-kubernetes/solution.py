"""Lab: a small Kubernetes manifest checker (worked answer).

check_manifest(docs) takes the parsed YAML documents and returns a list
of findings. Each finding is a dict with a rule id, the object and a
short message. The rules:

    K001  a container has no liveness or readiness probe
    K002  a container has no CPU or memory requests and limits
    K003  the pod may run as root (runAsNonRoot is not true)
    K004  allowPrivilegeEscalation is not false
    K005  readOnlyRootFilesystem is not true
    K006  the image uses :latest or has no tag
    K007  fewer than 2 replicas
    K008  no PodDisruptionBudget selects the pods

Run:  python3 handbook/labs/12g-kubernetes/solution.py
"""

import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
WORKLOADS = ("Deployment", "StatefulSet")


def load_docs(paths) -> list[dict]:
    """Read YAML files with safe_load_all and drop empty documents."""
    docs = []
    for path in paths:
        with open(path) as fh:
            docs += [d for d in yaml.safe_load_all(fh) if d]
    return docs


def finding(rule: str, obj: str, message: str) -> dict:
    return {"rule": rule, "object": obj, "message": message}


# [region probes]
def check_probes(obj: str, container: dict) -> list[dict]:
    """K001: Kubernetes needs both probes to restart and to route."""
    found = []
    for probe in ("livenessProbe", "readinessProbe"):
        if probe not in container:
            found.append(finding("K001", obj, f"no {probe}"))
    return found
# [end probes]


# [region resources]
def check_resources(obj: str, container: dict) -> list[dict]:
    """K002: requests let the scheduler and HPA work; limits cap use."""
    res = container.get("resources") or {}
    found = []
    for part in ("requests", "limits"):
        for kind in ("cpu", "memory"):
            if kind not in (res.get(part) or {}):
                found.append(finding("K002", obj, f"no {part}.{kind}"))
    return found
# [end resources]


# [region security]
def check_security(obj: str, pod_spec: dict, container: dict) -> list:
    """K003-K005: the container value wins over the pod value."""
    pod_sc = pod_spec.get("securityContext") or {}
    sc = container.get("securityContext") or {}
    found = []
    non_root = sc.get("runAsNonRoot", pod_sc.get("runAsNonRoot"))
    if non_root is not True:
        found.append(finding("K003", obj, "runAsNonRoot is not true"))
    if sc.get("allowPrivilegeEscalation") is not False:
        found.append(finding("K004", obj,
                             "allowPrivilegeEscalation is not false"))
    if sc.get("readOnlyRootFilesystem") is not True:
        found.append(finding("K005", obj,
                             "readOnlyRootFilesystem is not true"))
    return found
# [end security]


def check_image(obj: str, container: dict) -> list[dict]:
    """K006: a moving tag means you cannot say what is running."""
    image = container.get("image", "")
    if "@sha256:" in image:
        return []
    name = image.rsplit("/", 1)[-1]
    tag = name.split(":", 1)[1] if ":" in name else ""
    if tag in ("", "latest"):
        return [finding("K006", obj, f"image '{image}' not pinned")]
    return []


def selects(selector: dict, labels: dict) -> bool:
    wanted = (selector or {}).get("matchLabels") or {}
    return bool(wanted) and all(labels.get(k) == v
                                for k, v in wanted.items())


# [region replicas]
def check_replicas_and_pdb(workload: dict, pdbs: list[dict]) -> list:
    """K007, K008: two pods and a budget survive a node drain."""
    meta = workload["metadata"]
    obj = f"{workload['kind']}/{meta['name']}"
    found = []
    if workload["spec"].get("replicas", 1) < 2:
        found.append(finding("K007", obj, "fewer than 2 replicas"))
    labels = workload["spec"]["template"]["metadata"].get("labels", {})
    ns = meta.get("namespace", "default")
    if not any(p["metadata"].get("namespace", "default") == ns
               and selects(p["spec"].get("selector"), labels)
               for p in pdbs):
        found.append(finding("K008", obj, "no PodDisruptionBudget"))
    return found
# [end replicas]


# [region check]
def check_manifest(docs: list[dict]) -> list[dict]:
    pdbs = [d for d in docs if d.get("kind") == "PodDisruptionBudget"]
    found = []
    for d in docs:
        if d.get("kind") not in WORKLOADS:
            continue
        pod_spec = d["spec"]["template"]["spec"]
        for c in pod_spec.get("containers", []):
            obj = f"{d['kind']}/{d['metadata']['name']}/{c['name']}"
            found += check_probes(obj, c)
            found += check_resources(obj, c)
            found += check_security(obj, pod_spec, c)
            found += check_image(obj, c)
        found += check_replicas_and_pdb(d, pdbs)
    return found
# [end check]


def main(paths: list[str]) -> int:
    if not paths:
        base = HERE / "k8s" / "base"
        files = [f for f in sorted(base.glob("*.yaml"))
                 if f.name != "kustomization.yaml"]
        groups = [("k8s/base", files),
                  ("samples/bad-deployment.yaml",
                   [HERE / "samples" / "bad-deployment.yaml"])]
    else:
        groups = [(p, [Path(p)]) for p in paths]
    worst = 0
    for label, files in groups:
        docs = load_docs(files)
        kinds = sorted({d.get("kind", "?") for d in docs})
        found = check_manifest(docs)
        print(f"{label}: {len(docs)} objects, {len(found)} finding(s)")
        if not found:
            print(f"  {len(kinds)} kinds, all checks pass")
        for f in found:
            print(f"  {f['rule']} {f['object']}: {f['message']}")
        worst = max(worst, 1 if found else 0)
    return worst


if __name__ == "__main__":
    code = main(sys.argv[1:])
    sys.exit(code if sys.argv[1:] else 0)
