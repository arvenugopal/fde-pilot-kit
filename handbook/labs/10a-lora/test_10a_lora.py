"""Tests for the numpy LoRA lab."""

import numpy as np


def test_param_counts(lab):
    assert lab.full_param_count(4096, 4096) == 16_777_216
    assert lab.lora_param_count(4096, 4096, 8) == 65_536
    assert lab.lora_param_count(4096, 4096, 16) == 131_072
    assert lab.lora_param_count(4096, 1024, 16) == 81_920


def test_init_shapes_and_zero_b(lab):
    A, B = lab.init_lora(d_in=10, d_out=6, r=3, seed=0)
    assert A.shape == (3, 10)
    assert B.shape == (6, 3)
    assert np.all(B == 0)
    assert np.any(A != 0)


def test_zero_init_means_base_output(lab):
    rng = np.random.default_rng(0)
    W = rng.normal(size=(6, 10))
    x = rng.normal(size=(4, 10))
    A, B = lab.init_lora(10, 6, 3, seed=0)
    out = lab.lora_forward(x, W, A, B, alpha=16, r=3)
    assert np.allclose(out, x @ W.T)


def test_forward_uses_alpha_over_r(lab):
    W = np.zeros((2, 2))
    A = np.array([[1.0, 0.0]])        # r = 1
    B = np.array([[1.0], [0.0]])
    x = np.array([[3.0, 5.0]])
    out = lab.lora_forward(x, W, A, B, alpha=4, r=1)
    assert np.allclose(out, [[12.0, 0.0]])


def test_training_drops_loss_by_90_percent(lab):
    X, Y, W = lab.make_task()
    W_before = W.copy()
    A, B, losses = lab.train_lora(X, Y, W, r=4, alpha=8, steps=300,
                                  lr=0.1, seed=0)
    assert len(losses) == 300
    assert losses[-1] < 0.1 * losses[0]
    assert np.array_equal(W, W_before)   # the base stays frozen
    assert A.shape == (4, 32) and B.shape == (32, 4)


def test_rank_one_cannot_fit_rank_two(lab):
    X, Y, W = lab.make_task()
    _, _, losses = lab.train_lora(X, Y, W, r=1, alpha=2, steps=300,
                                  lr=0.1, seed=0)
    assert losses[-1] > 0.3 * losses[0]


def test_merge_matches_adapter_path(lab):
    X, Y, W = lab.make_task()
    A, B, _ = lab.train_lora(X, Y, W, r=4, alpha=8, steps=50, lr=0.1)
    merged = lab.merge(W, A, B, alpha=8, r=4)
    assert merged.shape == W.shape
    assert np.allclose(X @ merged.T, lab.lora_forward(X, W, A, B, 8, 4))


def test_memory_rules(lab):
    assert round(lab.finetune_memory_gb(7e9, "full"), 1) == 126.0
    assert round(lab.finetune_memory_gb(7e9, "lora"), 1) == 14.0
    assert round(lab.finetune_memory_gb(8e9, "qlora"), 1) == 4.0
    assert lab.llama_8b_lora_params(16) == 41_943_040


def test_data_files_are_valid(lab):
    for split in ("train", "valid", "test"):
        rows = lab.load_jsonl(lab.DATA / f"{split}.jsonl")
        assert rows, split
        assert all(lab.check_example(row) == [] for row in rows)


def test_check_example_finds_problems(lab):
    bad = {"messages": [{"role": "user", "content": "hi"}]}
    assert "last message is not from the assistant" in lab.check_example(bad)
    assert lab.check_example({}) == ["no messages list"]


def test_no_leak_between_train_and_test(lab):
    train = lab.load_jsonl(lab.DATA / "train.jsonl")
    test = lab.load_jsonl(lab.DATA / "test.jsonl")
    assert lab.find_leaks(train, test) == []
    copied = [{"messages": [{"role": "user",
                             "content": "How do I RESET my app PIN??"},
                            {"role": "assistant", "content": "x"}]}]
    assert lab.find_leaks(train, copied) == ["how do i reset my app pin"]
