"""Lab: read five pipeline formats and check them (worked answer).

pipeline_stages(path) reads a CodeBuild buildspec, a Cloud Build config,
an Azure Pipelines file, an OCI DevOps build spec or a GitHub Actions
workflow. It returns the steps in order, each with a stage name.
check_pipeline(stages) returns findings:

    P001  a deploy step comes before (or without) an eval gate
    P002  an image is pushed before (or without) a scan
    P003  a deploy step comes before (or without) signing
    P004  a plain-text secret in a variable or a command

Run:  python3 handbook/labs/12h-gitops-cicd/solution.py
"""

import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent

# [region rules]
# First match wins, so the order matters.
STAGE_RULES = [
    ("rollback", r"rollout undo|\brollback\b|roll back"),
    ("smoke", r"\bsmoke\b|curl .*healthz"),
    ("eval", r"\beval"),
    ("scan", r"\btrivy\b|\bgrype\b"),
    ("sign", r"cosign sign|cosign:\S+ sign|notation sign"),
    ("push", r"docker push|podman push|crane push|command: push"),
    ("build", r"docker build|buildx build|podman build|command: build"),
    ("deploy", r"kubectl apply|kubectl set image|gcloud deploy releases"
               r"|argocd app sync|helm upgrade|set_image\.py"),
    ("test", r"\bpytest\b"),
    ("lint", r"\bruff\b|\bflake8\b|\bhadolint\b|\byamllint\b"),
]
# [end rules]

SECRET_NAME = r"[A-Za-z0-9_]*(?:PASSWORD|PASSWD|SECRET|TOKEN|API_?KEY" \
              r"|ACCESS_KEY)[A-Za-z0-9_]*"
SECRET_PAIR = re.compile(rf"(?i)\b({SECRET_NAME})\s*[:=]\s*['\"]?([^\s'\"]+)")
SECRET_VALUE = re.compile(r"AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}"
                          r"|sk-[A-Za-z0-9-]{20,}|-----BEGIN [A-Z ]*KEY"
                          r"|docker login .*\s-p\s+(?!\$)\S+")
REFERENCE = re.compile(r"^(\$|arn:|projects/|ocid1\.|[A-Z_]+$)")


# [region classify]
def classify(text: str) -> str:
    """Name the stage of one step from its name and command text."""
    for stage, pattern in STAGE_RULES:
        if re.search(pattern, text, re.I):
            return stage
    return "other"
# [end classify]


def step(name: str, text: str) -> dict:
    return {"stage": classify(f"{name}\n{text}"), "name": name,
            "text": text}


def env_step(variables) -> list[dict]:
    """Plain variables become one step, so the secret check sees them."""
    if not variables:
        return []
    if isinstance(variables, list):                    # Azure list form
        pairs = [(v.get("name"), v.get("value")) for v in variables
                 if isinstance(v, dict)]
    else:
        pairs = list(variables.items())
    text = "\n".join(f"{k}: {v}" for k, v in pairs)
    return [{"stage": "other", "name": "env", "text": text}]


def as_text(value) -> str:
    if isinstance(value, list):
        return " ".join(as_text(v) for v in value if v not in ("", None))
    if isinstance(value, dict):
        return "\n".join(f"{k}: {as_text(v)}" for k, v in value.items())
    return str(value)


def from_buildspec(doc: dict) -> list[dict]:
    steps = env_step((doc.get("env") or {}).get("variables"))
    for phase in ("install", "pre_build", "build", "post_build"):
        for cmd in (doc.get("phases", {}).get(phase) or {}).get(
                "commands", []):
            steps.append(step(" ".join(cmd.split()[:3])[:32], cmd))
    return steps


def from_cloudbuild(doc: dict) -> list[dict]:
    steps = env_step(doc.get("substitutions"))
    for s in doc["steps"]:
        # The builder image name comes first: ".../docker build ..."
        text = as_text([s["name"], s.get("entrypoint", ""),
                        s.get("args", []), s.get("env", [])])
        steps.append(step(s.get("id", s["name"]), text))
    return steps


def azure_steps(job: dict) -> list:
    if "steps" in job:
        return job["steps"]
    run_once = job.get("strategy", {}).get("runOnce", {})
    out = list(run_once.get("deploy", {}).get("steps", []))
    hooks = run_once.get("on") or run_once.get(True) or {}   # YAML 1.1
    out += hooks.get("failure", {}).get("steps", [])
    return out


def from_azure(doc: dict) -> list[dict]:
    steps = env_step(doc.get("variables"))
    for stage in doc.get("stages", []):
        steps += env_step(stage.get("variables"))
        for job in stage.get("jobs", []):
            for s in azure_steps(job):
                name = s.get("displayName", s.get("task", "step"))
                text = as_text({k: v for k, v in s.items()
                                if k != "displayName"})
                steps.append(step(name, text))
    return steps


def from_oci(doc: dict) -> list[dict]:
    steps = env_step((doc.get("env") or {}).get("variables"))
    for s in doc.get("steps", []):
        steps.append(step(s.get("name", "step"), s.get("command", "")))
    return steps


def from_github(doc: dict) -> list[dict]:
    steps = env_step(doc.get("env"))
    for job_id, job in doc.get("jobs", {}).items():
        steps += env_step(job.get("env"))
        for s in job.get("steps", []):
            name = s.get("name", s.get("uses", job_id))
            text = as_text([s.get("run", ""), s.get("uses", ""),
                            s.get("with", {}), s.get("env", {})])
            steps.append(step(name, text))
    return steps


# [region detect]
def pipeline_stages(path) -> list[dict]:
    """Read one pipeline file and return its steps in order."""
    doc = yaml.safe_load(Path(path).read_text())
    if "phases" in doc:
        return from_buildspec(doc)
    if doc.get("component") == "build":
        return from_oci(doc)
    if "jobs" in doc and ("on" in doc or True in doc):  # YAML 1.1: on=True
        return from_github(doc)
    if "stages" in doc or "pool" in doc:
        return from_azure(doc)
    if isinstance(doc.get("steps"), list):
        return from_cloudbuild(doc)
    raise ValueError(f"{path}: unknown pipeline format")
# [end detect]


def first(stages: list[dict], name: str):
    return next((i for i, s in enumerate(stages) if s["stage"] == name),
                None)


def finding(rule: str, message: str) -> dict:
    return {"rule": rule, "message": message}


# [region order]
def order_findings(stages: list[dict]) -> list[dict]:
    """P001-P003: the gates must run before the step they protect."""
    found = []
    rules = [("P001", "deploy", "eval"), ("P002", "push", "scan"),
             ("P003", "deploy", "sign")]
    for rule, step_name, gate in rules:
        at, gate_at = first(stages, step_name), first(stages, gate)
        if at is None:
            continue
        if gate_at is None or gate_at > at:
            found.append(finding(
                rule, f"{step_name} '{stages[at]['name']}' runs before "
                      f"any {gate}"))
    return found
# [end order]


# [region secrets]
def secret_findings(stages: list[dict]) -> list[dict]:
    """P004: a value that is written out, not a reference to a store."""
    found = []
    for s in stages:
        for line in s["text"].splitlines():
            literal = [n for n, v in SECRET_PAIR.findall(line)
                       if not REFERENCE.match(v)]
            for name in literal:
                found.append(finding(
                    "P004", f"{s['name']}: {name} has a literal value"))
            if not literal and SECRET_VALUE.search(line):
                found.append(finding(
                    "P004", f"{s['name']}: looks like a real secret"))
    return found
# [end secrets]


def check_pipeline(stages: list[dict]) -> list[dict]:
    return order_findings(stages) + secret_findings(stages)


def summary(stages: list[dict]) -> str:
    names = []
    for s in stages:
        if s["stage"] != "other" and (not names or names[-1] != s["stage"]):
            names.append(s["stage"])
    return " > ".join(names)


def main(paths: list[str]) -> int:
    if not paths:
        files = sorted((HERE / "pipelines").glob("*.y*ml"))
        files.append(HERE / "samples" / "bad-buildspec.yml")
    else:
        files = [Path(p) for p in paths]
    worst = 0
    for path in files:
        stages = pipeline_stages(path)
        found = check_pipeline(stages)
        print(f"{path.name}: {len(found)} finding(s)")
        print(f"  {summary(stages)}")
        for f in found:
            print(f"  {f['rule']} {f['message']}")
        worst = max(worst, 1 if found else 0)
    return worst


if __name__ == "__main__":
    code = main(sys.argv[1:])
    sys.exit(code if sys.argv[1:] else 0)
