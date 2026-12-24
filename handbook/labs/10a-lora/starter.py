"""Starter: your exercise. solution.py has the answer.

Lab: LoRA from zero, in numpy.

We freeze a weight matrix W and learn a small low-rank change B @ A.
Shapes follow the LoRA paper: W is (d_out, d_in), A is (r, d_in),
B is (d_out, r). One input row x gives  x @ W.T + (alpha/r) x @ A.T @ B.T.

    python3 handbook/labs/10a-lora/solution.py
"""

import json
import re
import sys
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "data"


# [region counts]
def full_param_count(d_in, d_out):
    """Weights you train when you fine-tune the whole matrix."""
    return d_in * d_out


def lora_param_count(d_in, d_out, r):
    """Weights you train with LoRA: A has r*d_in, B has d_out*r."""
    # TODO: A has r * d_in numbers and B has d_out * r numbers. Return the
    # sum.
    raise NotImplementedError(
        "TODO lora_param_count: count the numbers in A and B")
# [end counts]


# [region memory]
# Rules of thumb from the Hugging Face "model memory anatomy" page:
# mixed precision + Adam = 6 (weights) + 8 (Adam) + 4 (gradients) bytes.
TRAIN_BYTES_PER_PARAM = 18
BASE_BYTES = {"full": None, "lora": 2.0, "qlora": 0.5}  # bf16, 4-bit


def finetune_memory_gb(params, method, adapter_params=0):
    """Rough GB for weights + optimizer, before activations and scales."""
    if method == "full":
        return params * TRAIN_BYTES_PER_PARAM / 1e9
    frozen = params * BASE_BYTES[method]
    trained = adapter_params * TRAIN_BYTES_PER_PARAM
    return (frozen + trained) / 1e9


def llama_8b_lora_params(r):
    """LoRA on every linear layer of a Llama 3.1 8B shaped model."""
    hidden, mlp, kv, layers = 4096, 14336, 1024, 32
    shapes = [(hidden, hidden), (hidden, kv), (hidden, kv), (hidden, hidden),
              (hidden, mlp), (hidden, mlp), (mlp, hidden)]  # q k v o up..
    per_layer = sum(lora_param_count(i, o, r) for i, o in shapes)
    return per_layer * layers
# [end memory]


# [region lora]
def init_lora(d_in, d_out, r, seed=0):
    """A gets small random numbers, B starts at zero (no change yet)."""
    rng = np.random.default_rng(seed)
    A = rng.normal(0.0, 1.0 / np.sqrt(d_in), size=(r, d_in))
    B = np.zeros((d_out, r))
    return A, B


def lora_forward(x, W, A, B, alpha, r):
    """Base output plus the scaled low-rank change."""
    # TODO: scale = alpha / r. Return x @ W.T + scale * (x @ A.T) @ B.T.
    raise NotImplementedError(
        "TODO lora_forward: base output + scale * x A^T B^T")


def merge(W, A, B, alpha, r):
    """One matrix for serving: W' = W + (alpha/r) B A."""
    # TODO: return W + (alpha / r) * (B @ A).
    raise NotImplementedError(
        "TODO merge: fold B A into W")
# [end lora]


# [region train]
def train_lora(X, Y, W, r, alpha, steps, lr, seed=0):
    """Plain gradient descent on A and B. W never changes.

    Loss is the mean squared error. Returns A, B and the loss per step.
    """
    # TODO: start with A, B = init_lora(...). In each step compute the error
    # (prediction - Y), save mean(error**2), then the gradients: grad_out = 2
    # * error / error.size, grad_B = scale * grad_out.T @ (X @ A.T), grad_A =
    # scale * (grad_out @ B).T @ X. Move A and B by -lr * gradient. Return A,
    # B, losses.
    raise NotImplementedError(
        "TODO train_lora: gradient descent on A and B only")
# [end train]


# [region data]
def load_jsonl(path):
    """One JSON object per line. Blank lines are skipped."""
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def check_example(example):
    """List the problems of one chat example. An empty list means ok."""
    problems = []
    messages = example.get("messages")
    if not isinstance(messages, list) or not messages:
        return ["no messages list"]
    roles = [m.get("role") for m in messages]
    if any(r not in ("system", "user", "assistant") for r in roles):
        problems.append(f"unknown role in {roles}")
    if roles[-1] != "assistant":
        problems.append("last message is not from the assistant")
    if "user" not in roles:
        problems.append("no user message")
    if any(not str(m.get("content", "")).strip() for m in messages):
        problems.append("empty content")
    return problems


def _norm(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def find_leaks(train, test):
    """User questions that appear in both splits (after normalising)."""
    def questions(rows):
        return {_norm(m["content"]) for row in rows
                for m in row["messages"] if m["role"] == "user"}
    return sorted(questions(train) & questions(test))
# [end data]


def make_task(d=32, n=256, true_rank=2, seed=1):
    """A frozen W and data whose best answer is W plus a rank-2 change."""
    rng = np.random.default_rng(seed)
    W = rng.normal(0.0, 1.0 / np.sqrt(d), size=(d, d))
    U = rng.normal(size=(d, true_rank))
    V = rng.normal(size=(true_rank, d))
    delta = 0.5 * U @ V / np.sqrt(d)
    X = rng.normal(size=(n, d))
    Y = X @ (W + delta).T
    return X, Y, W


def main():
    splits = {name: load_jsonl(DATA / f"{name}.jsonl")
              for name in ("train", "valid", "test")}
    bad = sum(bool(check_example(row)) for rows in splits.values()
              for row in rows)
    sizes = ", ".join(f"{k} {len(v)}" for k, v in splits.items())
    leaks = find_leaks(splits["train"], splits["test"])
    print(f"Data: {sizes}; bad rows {bad}; leaks train/test {len(leaks)}")
    print("Trainable weights for one 4096 x 4096 layer")
    full = full_param_count(4096, 4096)
    print(f"  full   : {full:>12,}")
    for r in (8, 16):
        lora = lora_param_count(4096, 4096, r)
        print(f"  r={r:<5}: {lora:>12,}  ({100 * lora / full:.2f}%)")

    adapter = llama_8b_lora_params(16)
    print(f"LoRA r=16 on all linear layers of an 8B model: {adapter:,}")
    print("Memory for weights + optimizer (GB, before activations)")
    for method in ("full", "lora", "qlora"):
        gb = finetune_memory_gb(8.0e9, method, adapter)
        print(f"  8B {method:<6}: {gb:6.1f}")

    X, Y, W = make_task()
    A, B, losses = train_lora(X, Y, W, r=4, alpha=8, steps=300, lr=0.1)
    drop = 100 * (1 - losses[-1] / losses[0])
    print(f"Training: loss {losses[0]:.4f} -> {losses[-1]:.6f} "
          f"({drop:.1f}% lower)")
    merged = merge(W, A, B, alpha=8, r=4)
    same = np.allclose(X @ merged.T, lora_forward(X, W, A, B, 8, 4))
    print(f"Merged weights give the same output: {same}")

    print("Rank sweep (alpha = 2r, 300 steps): loss lower by")
    for r in (1, 2, 4, 8):
        _, _, lr_losses = train_lora(X, Y, W, r=r, alpha=2 * r,
                                     steps=300, lr=0.1)
        print(f"  r={r}: {100 * (1 - lr_losses[-1] / lr_losses[0]):5.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
