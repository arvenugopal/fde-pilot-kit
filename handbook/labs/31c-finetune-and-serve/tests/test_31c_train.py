"""Lab 3: the adapter math, early stopping and checkpoints."""

import json

import numpy as np
import pytest
from track31c_pipeline import evaluate, train
from track31c_pipeline.models import N_OUT


def tiny(seed=0):
    rng = np.random.default_rng(seed)
    x = rng.random((5, 7))
    y = np.zeros((5, N_OUT))
    for i in range(5):
        y[i, i % 6] = 1
        y[i, 6 + i % 3] = 1
        y[i, 9 + i % 7] = 1
    w0 = rng.normal(size=(7, N_OUT))
    a = rng.normal(size=(7, 2))
    b = rng.normal(size=(2, N_OUT))
    bias = rng.normal(size=N_OUT)
    return x, y, w0, a, b, bias


def test_zero_b_means_the_tuned_model_starts_as_the_base():
    x, _, w0, a, b, bias = tiny()
    z0 = train.forward(x, w0, a, np.zeros_like(b), bias, 2.0)
    assert np.allclose(z0, x @ w0 + bias)


def test_gradients_match_finite_differences():
    x, y, w0, a, b, bias = tiny()
    _, ga, gb, gbias = train.loss_and_grads(x, y, w0, a, b, bias, 2.0, 0)
    eps = 1e-6
    for arr, grad in ((a, ga), (b, gb), (bias, gbias)):
        idx = (0,) * arr.ndim
        old = arr[idx]
        arr[idx] = old + eps
        up = train.loss_and_grads(x, y, w0, a, b, bias, 2.0, 0)[0]
        arr[idx] = old - eps
        down = train.loss_and_grads(x, y, w0, a, b, bias, 2.0, 0)[0]
        arr[idx] = old
        assert grad[idx] == pytest.approx((up - down) / (2 * eps),
                                          rel=1e-4, abs=1e-7)


def test_training_passes_the_gate(built):
    ok, why = evaluate.gate(built["metrics"]["v1"])
    assert ok, why


def test_base_model_does_not_pass(built):
    ok, _ = evaluate.gate(built["metrics"]["v0"])
    assert not ok


def test_early_stopping_stops_before_the_limit(built):
    log = built["result"]["log"]
    assert log["stopped_epoch"] < train.TrainConfig().max_epochs
    assert log["best_epoch"] <= log["stopped_epoch"]
    assert log["trainable_params"] < log["full_params"]


def test_experiment_log_is_written(built):
    path = built["out"] / "experiments" / "lora-r4-s7.json"
    log = json.loads(path.read_text())
    assert log["params"]["rank"] == 4 and log["history"]


def test_checkpoint_verifies_and_detects_tampering(built, tmp_path):
    folder = built["out"] / "checkpoints" / "best"
    manifest = train.verify(folder)
    assert set(manifest["files"]) >= {"lora_A.npy", "lora_B.npy"}
    copy = tmp_path / "ck"
    copy.mkdir()
    for f in folder.iterdir():
        (copy / f.name).write_bytes(f.read_bytes())
    (copy / "lora_B.npy").write_bytes(b"x" * 10)
    with pytest.raises(ValueError, match="hash mismatch"):
        train.verify(copy)


def test_same_seed_same_adapter(built, tmp_path):
    again = train.train(built["train"], built["val"], train.TrainConfig(),
                        tmp_path)
    assert again["adapter"]["manifest_sha256"] == \
        built["result"]["adapter"]["manifest_sha256"]


@pytest.mark.parametrize("cfg", [train.TrainConfig(rank=0),
                                 train.TrainConfig(lr=0),
                                 train.TrainConfig(patience=0)])
def test_bad_config_is_refused(cfg):
    with pytest.raises(ValueError):
        cfg.check()
