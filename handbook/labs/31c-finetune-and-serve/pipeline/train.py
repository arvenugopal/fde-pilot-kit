"""Lab 3: train a low-rank adapter on top of frozen base weights.

This is the LoRA idea, small enough to read in one sitting:

    logits = x @ (W0 + s * A @ B) + b      with s = alpha / rank

W0 is frozen. Only A, B and b learn. B starts at zero, so the tuned
model starts exactly equal to the base model.
"""

from __future__ import annotations

import hashlib
import io
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

from .features import Vocab
from .models import (
    HEADS,
    N_OUT,
    SLICES,
    LinearTicketModel,
    base_matrix,
    softmax_heads,
)


@dataclass(frozen=True)
class TrainConfig:
    rank: int = 4
    alpha: float = 8.0
    lr: float = 0.05
    max_epochs: int = 400
    patience: int = 25
    weight_decay: float = 1e-4
    init_scale: float = 0.1
    seed: int = 7

    def check(self) -> None:
        if not 1 <= self.rank <= 64:
            raise ValueError("rank must be 1..64")
        if not 0 < self.lr <= 1:
            raise ValueError("lr must be in (0, 1]")
        if self.patience < 1 or self.max_epochs < 1:
            raise ValueError("patience and max_epochs must be >= 1")


def one_hot(rows: list[dict]) -> np.ndarray:
    y = np.zeros((len(rows), N_OUT))
    for i, row in enumerate(rows):
        for head, labels in HEADS:
            j = labels.index(row["ticket"][head])
            y[i, SLICES[head].start + j] = 1.0
    return y


# [region lora]
def forward(x, w0, a, b_mat, bias, scale):
    """Base path plus the low-rank path. W0 never changes."""
    return x @ w0 + scale * (x @ a) @ b_mat + bias


def loss_and_grads(x, y, w0, a, b_mat, bias, scale, wd):
    n = x.shape[0]
    p = softmax_heads(forward(x, w0, a, b_mat, bias, scale))
    loss = -np.sum(y * np.log(p + 1e-12)) / n    # sum of 3 heads
    g = (p - y) / n                              # d loss / d logits
    xa = x @ a
    grad_b = scale * xa.T @ g + wd * b_mat
    grad_a = scale * x.T @ (g @ b_mat.T) + wd * a
    grad_bias = g.sum(axis=0)
    return loss, grad_a, grad_b, grad_bias
# [end lora]


class Adam:
    def __init__(self, shapes, lr, b1=0.9, b2=0.999, eps=1e-8):
        self.lr, self.b1, self.b2, self.eps = lr, b1, b2, eps
        self.m = [np.zeros(s) for s in shapes]
        self.v = [np.zeros(s) for s in shapes]
        self.t = 0

    def step(self, params, grads):
        self.t += 1
        for i, (p, g) in enumerate(zip(params, grads)):
            self.m[i] = self.b1 * self.m[i] + (1 - self.b1) * g
            self.v[i] = self.b2 * self.v[i] + (1 - self.b2) * g * g
            mh = self.m[i] / (1 - self.b1 ** self.t)
            vh = self.v[i] / (1 - self.b2 ** self.t)
            p -= self.lr * mh / (np.sqrt(vh) + self.eps)


def _npy_bytes(arr: np.ndarray) -> bytes:
    """Round, cast to float32, save. Same bytes on every machine."""
    buf = io.BytesIO()
    np.save(buf, np.round(arr, 6).astype(np.float32), allow_pickle=False)
    return buf.getvalue()


def save_arrays(folder: Path, arrays: dict, meta: dict) -> dict:
    """Write arrays plus a manifest of sha256 hashes. Returns it."""
    folder.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, arr in arrays.items():
        if isinstance(arr, Vocab):
            data = json.dumps(arr.words).encode()
            fname = f"{name}.json"
        elif arr.dtype == np.int8:
            buf = io.BytesIO()
            np.save(buf, arr, allow_pickle=False)
            data, fname = buf.getvalue(), f"{name}.npy"
        else:
            data, fname = _npy_bytes(arr), f"{name}.npy"
        (folder / fname).write_bytes(data)
        files[fname] = {"sha256": hashlib.sha256(data).hexdigest(),
                        "bytes": len(data)}
    manifest = {**meta, "files": files}
    body = json.dumps(manifest, indent=2, sort_keys=True)
    (folder / "manifest.json").write_text(body + "\n")
    manifest["manifest_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return manifest


def verify(folder: Path) -> dict:
    """Check every file against the manifest before you load it."""
    manifest = json.loads((folder / "manifest.json").read_text())
    for fname, info in manifest["files"].items():
        data = (folder / fname).read_bytes()
        if hashlib.sha256(data).hexdigest() != info["sha256"]:
            raise ValueError(f"hash mismatch: {folder / fname}")
    return manifest


def train(train_rows, val_rows, cfg: TrainConfig, out_dir: Path) -> dict:
    """Train, keep the best checkpoint, write the experiment log."""
    cfg.check()
    vocab = Vocab.build([r["text"] for r in train_rows])
    x_tr, y_tr = vocab.encode([r["text"] for r in train_rows]), \
        one_hot(train_rows)
    x_va, y_va = vocab.encode([r["text"] for r in val_rows]), \
        one_hot(val_rows)
    w0 = base_matrix(vocab)
    rng = np.random.default_rng(cfg.seed)
    a = rng.normal(0, cfg.init_scale, (len(vocab), cfg.rank))
    b_mat = np.zeros((cfg.rank, N_OUT))
    bias = np.zeros(N_OUT)
    scale = cfg.alpha / cfg.rank
    opt = Adam([a.shape, b_mat.shape, bias.shape], cfg.lr)
    best = {"val_loss": float("inf"), "epoch": 0}
    history, wait = [], 0
    for epoch in range(1, cfg.max_epochs + 1):
        loss, ga, gb, gbias = loss_and_grads(
            x_tr, y_tr, w0, a, b_mat, bias, scale, cfg.weight_decay)
        opt.step([a, b_mat, bias], [ga, gb, gbias])
        val_loss = loss_and_grads(x_va, y_va, w0, a, b_mat, bias,
                                  scale, 0.0)[0]
        if epoch % 25 == 0 or epoch == 1:
            history.append({"epoch": epoch,
                            "train_loss": round(float(loss), 4),
                            "val_loss": round(float(val_loss), 4)})
        if val_loss < best["val_loss"] - 1e-4:
            best = {"val_loss": val_loss, "epoch": epoch}
            kept = (a.copy(), b_mat.copy(), bias.copy())
            wait = 0
        else:
            wait += 1
            if wait >= cfg.patience:
                break                      # early stopping
    a, b_mat, bias = kept
    adapter = save_arrays(
        out_dir / "checkpoints" / "best",
        {"lora_A": a, "lora_B": b_mat, "bias": bias, "vocab": vocab},
        {"kind": "lora-adapter", "epoch": best["epoch"],
         "rank": cfg.rank, "alpha": cfg.alpha})
    merged = w0 + scale * a @ b_mat
    trainable = a.size + b_mat.size + bias.size
    log = {
        "run_id": f"lora-r{cfg.rank}-s{cfg.seed}",
        "params": asdict(cfg),
        "data": {"train_rows": len(train_rows),
                 "val_rows": len(val_rows), "vocab": len(vocab)},
        "trainable_params": int(trainable),
        "full_params": int(w0.size + bias.size),
        "stopped_epoch": epoch, "best_epoch": best["epoch"],
        "best_val_loss": round(float(best["val_loss"]), 4),
        "history": history,
        "adapter_manifest_sha256": adapter["manifest_sha256"],
    }
    exp = out_dir / "experiments" / f"{log['run_id']}.json"
    exp.parent.mkdir(parents=True, exist_ok=True)
    exp.write_text(json.dumps(log, indent=2) + "\n")
    return {"log": log, "vocab": vocab, "w0": w0, "merged": merged,
            "bias": bias, "adapter": adapter,
            "base_model": LinearTicketModel(vocab, w0, np.zeros(N_OUT),
                                            "base"),
            "tuned_model": LinearTicketModel(vocab, merged, bias,
                                             "tuned-lora")}


def save_model(folder: Path, vocab: Vocab, w: np.ndarray,
               bias: np.ndarray, meta: dict) -> dict:
    """The merged model the server loads: W0 + s*A@B in one matrix."""
    return save_arrays(folder, {"W": w, "bias": bias, "vocab": vocab},
                       {"kind": "merged-float32", **meta})


def load_model(folder: Path, name: str = "linear") -> LinearTicketModel:
    manifest = verify(folder)
    vocab = Vocab(json.loads((folder / "vocab.json").read_text()))
    bias = np.load(folder / "bias.npy").astype(np.float64)
    if manifest["kind"] == "int8":
        q = np.load(folder / "W_q.npy")
        scale = np.load(folder / "W_scale.npy").astype(np.float64)
        w = q.astype(np.float64) * scale
    else:
        w = np.load(folder / "W.npy").astype(np.float64)
    return LinearTicketModel(vocab, w, bias, name)
