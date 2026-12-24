"""Starter: your exercise. solution.py has the answer.

Lab: quantize a weight matrix and measure what it costs you.

    python3 handbook/labs/10b-quantization/solution.py
    python3 handbook/labs/10b-quantization/solution.py --outliers 0
"""

import argparse
import sys

import numpy as np


# [region absmax]
def quantize_absmax(w, bits):
    """Symmetric quantization: one scale for the whole tensor.

    The largest |w| maps to the largest integer, qmax = 2**(bits-1) - 1.
    """
    # TODO: qmax = 2**(bits-1) - 1, scale = max|w| / qmax (use 1.0 if max is
    # 0). q = round(w / scale), clipped to [-qmax, qmax], as np.int8. Return
    # q, scale.
    raise NotImplementedError(
        "TODO quantize_absmax: return (q, scale)")


def dequantize(q, scale):
    """Back to floats. `scale` can be one number or one per group."""
    # TODO: multiply q (as float32) by scale.
    raise NotImplementedError(
        "TODO dequantize: q times scale")
# [end absmax]


# [region zeropoint]
def quantize_zeropoint(w, bits):
    """Asymmetric: map [min, max] onto 0 .. 2**bits - 1."""
    levels = 2 ** bits - 1
    low, high = float(np.min(w)), float(np.max(w))
    scale = (high - low) / levels if high > low else 1.0
    zero = int(round(-low / scale))
    q = np.clip(np.round(w / scale) + zero, 0, levels).astype(np.int32)
    return q, scale, zero


def dequantize_zeropoint(q, scale, zero):
    return (q.astype(np.float32) - zero) * scale
# [end zeropoint]


# [region group]
def quantize_groupwise(w, bits, group):
    """One absmax scale per `group` numbers along each row.

    Returns q with shape (rows, cols // group, group) and scales with
    shape (rows, cols // group, 1), so dequantize(q, scales) works.
    """
    # TODO: raise ValueError if cols % group. Reshape w to (rows, cols //
    # group, group). One scale per block: max|block| / qmax, with
    # keepdims=True. Then round, clip and cast like quantize_absmax. Return q,
    # scales.
    raise NotImplementedError(
        "TODO quantize_groupwise: one scale per group")
# [end group]


# [region memory]
def model_memory_gb(params_billion, bits, overhead=1.2):
    """Weights only, times an overhead for cache and runtime. 1 GB = 1e9 B."""
    # TODO: params_billion x bits / 8 gives GB for the weights. Multiply by
    # overhead.
    raise NotImplementedError(
        "TODO model_memory_gb: billions x bits / 8 x overhead")
# [end memory]


# [region report]
def error_report(w, bits, group=None):
    """Mean absolute error after quantize -> dequantize."""
    if group is None:
        q, scale = quantize_absmax(w, bits)
        back = dequantize(q, scale)
    else:
        q, scales = quantize_groupwise(w, bits, group)
        back = dequantize(q, scales).reshape(w.shape)
    return float(np.mean(np.abs(w - back)))


def output_error(w, x, bits, group=None):
    """How much the layer output y = x @ w.T moves, as a share of |y|."""
    if group is None:
        q, scale = quantize_absmax(w, bits)
        back = dequantize(q, scale)
    else:
        q, scales = quantize_groupwise(w, bits, group)
        back = dequantize(q, scales).reshape(w.shape)
    y, y_q = x @ w.T, x @ back.T
    return float(np.linalg.norm(y - y_q) / np.linalg.norm(y))
# [end report]


def make_weights(rows=256, cols=256, outliers=8, seed=0):
    """Normal weights, plus a few large outliers like real LLM layers."""
    rng = np.random.default_rng(seed)
    w = rng.normal(0.0, 0.02, size=(rows, cols)).astype(np.float32)
    idx = rng.choice(w.size, size=outliers, replace=False)
    w.flat[idx] = rng.choice([-1.0, 1.0], size=outliers) * 0.5
    return w


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--outliers", type=int, default=8,
                        help="how many large weights to plant")
    args = parser.parse_args(argv)
    w = make_weights(outliers=args.outliers)
    x = np.random.default_rng(1).normal(size=(64, 256)).astype(np.float32)
    print(f"Weights: {w.shape}, std {w.std():.4f}, max |w| "
          f"{np.abs(w).max():.2f}")
    print(f"{'method':<22} {'mean abs error':>15} {'output error':>13}")
    for label, bits, group in [("int8 per-tensor", 8, None),
                               ("int4 per-tensor", 4, None),
                               ("int4 groups of 64", 4, 64),
                               ("int4 groups of 32", 4, 32)]:
        mae = error_report(w, bits, group)
        out = output_error(w, x, bits, group)
        print(f"{label:<22} {mae:>15.6f} {100 * out:>12.2f}%")
    clean = make_weights(outliers=0)
    print("Same size, no outliers: int4 per-tensor output error "
          f"{100 * output_error(clean, x, 4):.2f}%")
    skewed = np.random.default_rng(2).uniform(-0.1, 0.9, size=4096)
    q, scale = quantize_absmax(skewed, 8)
    sym = np.mean(np.abs(skewed - dequantize(q, scale)))
    q, scale, zero = quantize_zeropoint(skewed, 8)
    asym = np.mean(np.abs(skewed - dequantize_zeropoint(q, scale, zero)))
    print(f"Skewed [-0.1, 0.9] 8-bit: absmax {sym:.6f}, "
          f"zero-point {asym:.6f} (zero={zero})")
    print("Memory for weights x 1.2 overhead (GB)")
    for params in (8, 70):
        row = ", ".join(f"{b}-bit {model_memory_gb(params, b):.1f}"
                        for b in (16, 8, 4))
        print(f"  {params}B: {row}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
