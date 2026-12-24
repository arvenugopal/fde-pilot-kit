"""Pin the image of a kustomize overlay to a digest (the GitOps step).

    python3 handbook/labs/12h-gitops-cicd/set_image.py \
        handbook/labs/12g-kubernetes/k8s/overlays/eks/kustomization.yaml \
        111122223333.dkr.ecr.ap-southeast-1.amazonaws.com/app@sha256:...

It edits the newTag or digest line in place and keeps the comments, so
the Git diff that Argo CD deploys is one readable line.
"""

import re
import sys
from pathlib import Path

LINE = re.compile(r"^(\s+)(newTag|digest):.*$", re.M)


def set_image(text: str, image_ref: str) -> str:
    name, sep, digest = image_ref.partition("@")
    if not sep or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise ValueError("give the image as name@sha256:<64 hex digits>")
    if not LINE.search(text):
        raise ValueError("no newTag or digest line in the images list")
    text = LINE.sub(lambda m: f"{m.group(1)}digest: {digest}", text, 1)
    return re.sub(r"^(\s+)newName:.*$", lambda m: f"{m.group(1)}newName: "
                  f"{name}", text, count=1, flags=re.M)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    path.write_text(set_image(path.read_text(), sys.argv[2]))
    print(f"{path}: image set to {sys.argv[2]}")
