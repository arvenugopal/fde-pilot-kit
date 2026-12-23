"""`fde new`: lay out a pilot folder that runs, tests and deploys on day one."""

from __future__ import annotations

import shutil
from pathlib import Path

from . import APP_KINDS

TEMPLATES = Path(__file__).parent / "templates"
REGIONS = {"aws": "ap-southeast-1", "gcp": "asia-southeast1", "azure": "southeastasia"}


def assets_dir() -> Path:
    """deploy/ ships inside the wheel as fdekit/_assets/deploy; in a source checkout it is at the repo root."""
    packaged = Path(__file__).parent / "_assets" / "deploy"
    if packaged.exists():
        return packaged
    return Path(__file__).resolve().parents[2] / "deploy"


PILOT_README = """# {name}

Pilot created with `fde new {kind}`. Everything below runs from this folder's parent.

```bash
fde eval {name}            # run the eval set, writes reports/eval-latest.md
fde pick {name}            # compare the candidate models in pilot.yaml
fde serve {name}           # http://localhost:8080
fde handover {name}        # architecture, runbook, cost, ROI, checklist in handover/
```

Replace the sample data and the eval items with the customer's own before quoting any number.
"""

WORKFLOW = """name: pilot-evals
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
jobs:
  eval-gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install "fde-pilot-kit @ git+https://github.com/arvenugopal/fde-pilot-kit"
      - name: Release gate (score floor, no regression, every attack stopped)
        run: fde eval . --gate
"""


def create(
    kind: str, dest: Path, cloud: str = "aws", region: str | None = None, force: bool = False
) -> list[Path]:
    if kind not in APP_KINDS:
        raise ValueError(f"kind must be one of {', '.join(APP_KINDS)}")
    if cloud not in REGIONS:
        raise ValueError("cloud must be aws, gcp or azure")
    dest = Path(dest)
    if dest.exists() and any(dest.iterdir()) and not force:
        raise FileExistsError(f"{dest} is not empty (use --force to write into it)")
    name = dest.name
    shutil.copytree(TEMPLATES / kind, dest, dirs_exist_ok=True)
    cfg = dest / "pilot.yaml"
    cfg.write_text(
        cfg.read_text()
        .replace("{{name}}", name)
        .replace("{{cloud}}", cloud)
        .replace("{{region}}", region or REGIONS[cloud])
    )
    assets = assets_dir()
    shutil.copytree(
        assets / "terraform" / cloud,
        dest / "infra" / cloud,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(".terraform", "*.tfstate*", ".terraform.lock.hcl"),
    )
    shutil.copy(assets / "docker" / "Dockerfile.pilot", dest / "Dockerfile")
    (dest / ".github" / "workflows").mkdir(parents=True, exist_ok=True)
    (dest / ".github" / "workflows" / "pilot-evals.yml").write_text(WORKFLOW)
    (dest / "README.md").write_text(PILOT_README.format(name=name, kind=kind))
    (dest / ".gitignore").write_text(".fde/\n.terraform/\n*.tfstate*\n.env\n")
    return sorted(p for p in dest.rglob("*") if p.is_file())
