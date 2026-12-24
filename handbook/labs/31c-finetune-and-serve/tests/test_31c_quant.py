"""Lab 5: int8 keeps quality, int4 loses some, sizes shrink."""

import numpy as np
from track31c_pipeline import quantize, train


def test_round_trip_error_is_within_half_a_step():
    w = np.random.default_rng(1).normal(size=(40, 16))
    q, s = quantize.quantize_int8(w)
    err = np.abs(quantize.dequantize(q, s) - w)
    assert np.all(err <= s / 2 + 1e-6)
    assert q.dtype == np.int8 and q.min() >= -127


def test_zero_column_does_not_divide_by_zero():
    w = np.zeros((3, 2))
    w[:, 1] = [1, -2, 3]
    q, s = quantize.quantize_int8(w)
    assert np.all(q[:, 0] == 0) and np.isfinite(s).all()


def test_int4_has_more_error_than_int8():
    w = np.random.default_rng(2).normal(size=(50, 16))
    e8 = quantize.error_stats(w, 8)["max_abs_error"]
    e4 = quantize.error_stats(w, 4)["max_abs_error"]
    assert e4 > e8 * 5


def test_int8_model_agrees_with_float(built):
    test = built["test"]
    texts = [r["text"] for r in test]
    f = train.load_model(built["out"] / "models" / "v1").predict(texts)
    q = train.load_model(built["out"] / "models" / "v2").predict(texts)
    agree = sum(a == b for a, b in zip(f, q)) / len(texts)
    assert agree >= 0.97


def test_int8_file_is_smaller(built):
    m1 = train.verify(built["out"] / "models" / "v1")
    m2 = train.verify(built["out"] / "models" / "v2")
    w_bytes = m1["files"]["W.npy"]["bytes"]
    q_bytes = m2["files"]["W_q.npy"]["bytes"]
    assert q_bytes < w_bytes / 3
