"""Tests for the quantization lab."""

import numpy as np
import pytest


def test_absmax_int8_round_trip_is_close(lab):
    w = np.random.default_rng(0).normal(0, 0.02, size=(64, 64))
    q, scale = lab.quantize_absmax(w, 8)
    assert q.dtype == np.int8
    assert q.max() <= 127 and q.min() >= -127
    assert np.isclose(scale, np.abs(w).max() / 127)
    back = lab.dequantize(q, scale)
    assert np.max(np.abs(w - back)) <= scale / 2 + 1e-9


def test_absmax_known_numbers(lab):
    w = np.array([0.5, -1.0, 0.25, 0.0])
    q, scale = lab.quantize_absmax(w, 4)        # qmax = 7
    assert np.isclose(scale, 1.0 / 7)
    assert q.tolist() == [4, -7, 2, 0]


def test_int8_error_small(lab):
    w = lab.make_weights(outliers=0)
    # under 5% of the typical weight size
    assert lab.error_report(w, 8) < 0.05 * np.abs(w).mean()


def test_int4_worse_than_int8(lab):
    w = lab.make_weights()
    assert lab.error_report(w, 4) > 5 * lab.error_report(w, 8)


def test_groupwise_beats_per_tensor_with_outliers(lab):
    w = lab.make_weights(outliers=8)
    per_tensor = lab.error_report(w, 4)
    grouped = lab.error_report(w, 4, group=64)
    assert grouped < per_tensor / 3


def test_groupwise_shapes(lab):
    w = lab.make_weights(rows=4, cols=128)
    q, scales = lab.quantize_groupwise(w, 4, 32)
    assert q.shape == (4, 4, 32)
    assert scales.shape == (4, 4, 1)
    back = lab.dequantize(q, scales).reshape(w.shape)
    assert back.shape == w.shape
    with pytest.raises(ValueError):
        lab.quantize_groupwise(w, 4, 48)


def test_model_memory(lab):
    assert lab.model_memory_gb(8, 16) == pytest.approx(19.2)
    assert lab.model_memory_gb(8, 4) == pytest.approx(4.8)
    assert lab.model_memory_gb(70, 4) == pytest.approx(42.0)
    assert lab.model_memory_gb(70, 16, overhead=1.0) == pytest.approx(140)


def test_zeropoint_beats_absmax_on_skewed_values(lab):
    v = np.random.default_rng(2).uniform(-0.1, 0.9, size=4096)
    q, scale = lab.quantize_absmax(v, 8)
    sym = np.mean(np.abs(v - lab.dequantize(q, scale)))
    q, scale, zero = lab.quantize_zeropoint(v, 8)
    asym = np.mean(np.abs(v - lab.dequantize_zeropoint(q, scale, zero)))
    assert q.min() >= 0 and q.max() <= 255
    assert asym < sym
