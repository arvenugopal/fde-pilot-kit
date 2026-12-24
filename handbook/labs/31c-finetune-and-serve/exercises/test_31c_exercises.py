"""Tests for exercises/starter.py (or solution.py with LAB=solution)."""

import numpy as np
import pytest


def test_scrub_pii(lab):
    out = lab.scrub_pii("Mail a.b@example.com or call 9123 4567. "
                        "Card 4111 1111 1111 1111. Fee SGD 2,400.")
    assert out == ("Mail [EMAIL] or call [PHONE]. Card [CARD]. "
                   "Fee SGD 2,400.")


def test_split_of_is_stable_and_balanced(lab):
    assert lab.split_of("Lost card!") == lab.split_of("  lost CARD")
    counts = {"train": 0, "val": 0, "test": 0}
    for i in range(3000):
        counts[lab.split_of(f"message number {i}")] += 1
    assert 0.17 < counts["test"] / 3000 < 0.23
    assert 0.12 < counts["val"] / 3000 < 0.18


def test_macro_f1(lab):
    assert lab.macro_f1(["a", "b"], ["a", "b"], ["a", "b"]) == 1.0
    assert lab.macro_f1(["a", "b"], ["a", "a"], ["a", "b"]) == \
        pytest.approx((2 / 3 + 0) / 2)
    assert lab.macro_f1(["a"], ["a"], ["a", "zzz"]) == 1.0


def test_lora_forward(lab):
    rng = np.random.default_rng(0)
    x, w0 = rng.random((3, 5)), rng.random((5, 4))
    a, b = rng.random((5, 2)), np.zeros((2, 4))
    assert np.allclose(lab.lora_forward(x, w0, a, b, 8, 2), x @ w0)
    b = rng.random((2, 4))
    want = x @ w0 + 4 * (x @ a) @ b
    assert np.allclose(lab.lora_forward(x, w0, a, b, 8, 2), want)


def test_quantize_int8(lab):
    w = np.array([[0.5, -2.0, 0.0], [-1.0, 1.0, 0.0]])
    q, s = lab.quantize_int8(w)
    assert q.dtype == np.int8
    assert q.tolist() == [[64, -127, 0], [-127, 64, 0]]
    assert np.allclose(q * s, w, atol=np.max(s) / 2)


def test_canary_route(lab):
    assert lab.canary_route("u1", 0) == "production"
    assert lab.canary_route("u1", 100) == "canary"
    share = sum(lab.canary_route(f"u{i}", 10) == "canary"
                for i in range(3000)) / 3000
    assert 0.08 < share < 0.12
    assert lab.canary_route("u5", 30) == lab.canary_route("u5", 30)
