"""Lab 5: store the tuned weights as int8 and measure what it costs.

Symmetric, per output column: w is about q * scale, q in -127..127.
One byte per weight instead of four, plus one scale per column.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .train import save_arrays


# [region int8]
def quantize_int8(w: np.ndarray, bits: int = 8):
    """One scale per column, so a big column cannot crush a small one.

    bits=4 keeps 15 levels (-7..7). We still store it in an int8 here;
    a real int4 format packs two weights into one byte.
    """
    top = 2 ** (bits - 1) - 1                 # 127 for 8 bits, 7 for 4
    w32 = np.round(w, 6).astype(np.float32).astype(np.float64)
    scale = np.abs(w32).max(axis=0) / top
    scale = np.where(scale == 0, 1.0, scale)
    q = np.clip(np.round(w32 / scale), -top, top).astype(np.int8)
    return q, scale.astype(np.float32)


def dequantize(q: np.ndarray, scale: np.ndarray) -> np.ndarray:
    return q.astype(np.float64) * scale.astype(np.float64)
# [end int8]


def save_int8(folder: Path, vocab, w, bias, meta: dict) -> dict:
    q, scale = quantize_int8(w)
    return save_arrays(folder, {"W_q": q, "W_scale": scale,
                                "bias": bias, "vocab": vocab},
                       {"kind": "int8", **meta})


def error_stats(w: np.ndarray, bits: int = 8) -> dict:
    q, scale = quantize_int8(w, bits)
    err = np.abs(dequantize(q, scale) - w)
    return {"max_abs_error": float(err.max()),
            "mean_abs_error": float(err.mean())}
