"""Tests for the code of Chapter 05."""
import importlib
import sys
from math import isclose, log
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parent))

import attention as att
import calc_ch05 as calc
import gradient as grad
import kv_cache
import next_token
import sampling


# ---------- tokens (needs tiktoken and its data file) ----------
def _tokens_demo():
    pytest.importorskip("tiktoken")
    import tokens_demo
    try:
        tokens_demo.pieces("a")
    except Exception as error:             # no network for the data file
        pytest.skip(f"tokenizer data not available: {error}")
    return tokens_demo


def test_strawberry_depends_on_the_space():
    demo = _tokens_demo()
    assert demo.pieces("strawberry") == ["st", "raw", "berry"]
    assert demo.pieces(" strawberry") == [" strawberry"]


def test_pieces_join_back_to_the_text():
    demo = _tokens_demo()
    for text in ("The invoice is overdue.", "Rechnung überfällig", ""):
        assert "".join(demo.pieces(text)) == text


def test_other_languages_need_more_tokens_for_this_message():
    demo = _tokens_demo()
    for encoding in ("o200k_base", "cl100k_base"):
        n = {k: demo.count(v, encoding) for k, v in demo.TEXTS.items()}
        assert n["English"] < n["German"] < n["Arabic"]


# ---------- next token ----------
def test_bigram_probabilities_and_generation():
    model = next_token.train(next_token.CORPUS)
    assert model["the"] == {"pump": 0.75, "filter": 0.25}
    assert all(isclose(sum(p.values()), 1) for p in model.values())
    assert next_token.generate(model, "the filter") == "the filter is broken"


def test_generation_edge_cases():
    model = next_token.train(next_token.CORPUS)
    assert next_token.generate(model, "") == ""
    assert next_token.generate(model, "zebra") == "zebra"
    assert next_token.generate(model, "the", max_tokens=1) == "the pump"
    assert next_token.train([]) == {}
    loop = next_token.train(["a b a b a"])
    assert len(next_token.generate(loop, "a", max_tokens=5).split()) == 6


def test_loss():
    assert next_token.loss(1.0) == 0
    assert isclose(next_token.loss(0.5), log(2))


# ---------- attention ----------
def _qkv():
    return att.X @ att.W_Q, att.X @ att.W_K, att.X @ att.W_V


def test_it_attends_mostly_to_server():
    _, w = att.attention(*_qkv())
    assert w[2].argmax() == 0
    assert np.allclose(w[2], [0.795, 0.011, 0.193], atol=0.001)


def test_weights_sum_to_one_and_mask_hides_the_future():
    _, w = att.attention(*_qkv())
    assert np.allclose(w.sum(axis=1), 1)
    assert np.allclose(np.triu(w, k=1), 0)
    _, open_w = att.attention(*_qkv(), causal=False)
    assert open_w[0, 2] > 0


def test_attention_matches_a_slow_loop():
    rng = np.random.default_rng(1)
    q, k, v = (rng.normal(size=(6, 4)) for _ in range(3))
    fast, _ = att.attention(q, k, v)
    for i in range(6):
        s = np.array([q[i] @ k[j] / 2 for j in range(i + 1)])
        w = np.exp(s) / np.exp(s).sum()
        assert np.allclose(fast[i], sum(w[j] * v[j] for j in range(i + 1)))


def test_softmax_is_stable_for_large_scores():
    w = att.softmax(np.array([[1000.0, 1000.0], [-1000.0, 0.0]]))
    assert np.allclose(w, [[0.5, 0.5], [0.0, 1.0]])


def test_later_tokens_do_not_change_earlier_results():
    q, k, v = _qkv()
    full, _ = att.attention(q, k, v)
    short, _ = att.attention(q[:2], k[:2], v[:2])
    assert np.allclose(full[:2], short)


def test_kv_cache_gives_the_same_numbers():
    full, _ = att.attention(*_qkv())
    cache = att.KVCache()
    step_by_step = np.array([cache.step(x) for x in att.X])
    assert np.allclose(full, step_by_step)


def test_multi_head():
    rng = np.random.default_rng(2)
    x = rng.normal(size=(5, 8))
    w_q, w_k, w_v = (rng.normal(size=(8, 8)) for _ in range(3))
    one = att.multi_head(x, w_q, w_k, w_v, np.eye(8), heads=1)
    assert np.allclose(one, att.attention(x @ w_q, x @ w_k, x @ w_v)[0])
    four = att.multi_head(x, w_q, w_k, w_v, np.eye(8), heads=4)
    assert four.shape == x.shape
    first = att.attention((x @ w_q)[:, :2], (x @ w_k)[:, :2],
                          (x @ w_v)[:, :2])[0]
    assert np.allclose(four[:, :2], first)
    with pytest.raises(ValueError):
        att.multi_head(x, w_q, w_k, w_v, np.eye(8), heads=3)


def test_attention_needs_a_token():
    with pytest.raises(ValueError):
        att.attention(np.zeros((0, 2)), np.zeros((0, 2)), np.zeros((0, 2)))


def test_order_matters_only_with_a_mask():
    """Two layers, no position signal, first two tokens swapped."""
    def two_layers(x, causal):
        for _ in range(2):
            new, _ = att.attention(x @ att.W_Q, x @ att.W_K, x @ att.W_V,
                                   causal=causal)
            x = x + new
        return x[-1]
    swapped = att.X[[1, 0, 2]]
    assert np.allclose(two_layers(att.X, False), two_layers(swapped, False))
    assert not np.allclose(two_layers(att.X, True),
                           two_layers(swapped, True))


def test_spread_of_dot_products_grows_with_the_root_of_the_size():
    rng = np.random.default_rng(3)
    for size in (16, 256):
        q, k = rng.normal(size=(2, 20_000, size))
        products = (q * k).sum(axis=1)
        assert isclose(products.std(), size ** 0.5, rel_tol=0.05)
        assert isclose((products / size ** 0.5).std(), 1, rel_tol=0.05)


# ---------- gradient ----------
def _loss(weight, x=2.0, target=6.0):
    return (weight * x - target) ** 2


def test_gradient_matches_a_small_nudge():
    for weight in (-3.0, 0.0, 2.9, 3.0, 10.0):
        _, _, gradient = grad.train_step(weight, 2.0, 6.0, 0.1)
        nudge = (_loss(weight + 1e-5) - _loss(weight - 1e-5)) / 2e-5
        assert isclose(gradient, nudge, abs_tol=1e-4)


def test_learning_rate_small_enough_and_too_large():
    small = large = 0.0
    for _ in range(30):
        small, _, _ = grad.train_step(small, 2.0, 6.0, 0.1)
        large, _, _ = grad.train_step(large, 2.0, 6.0, 0.3)
    assert isclose(small, 3.0, abs_tol=1e-6)
    assert abs(large) > 1_000


def test_perfect_weight_does_not_move():
    assert grad.train_step(3.0, 2.0, 6.0, 0.1) == (3.0, 0.0, 0.0)


def test_score_gradient_is_probability_minus_target():
    scores = {"broken": 1.1, "loud": 0.0, "hot": -2.0}
    probs = sampling.probabilities(scores, 1.0)
    result = grad.score_gradients(probs, "loud")
    for token in scores:
        up, down = dict(scores), dict(scores)
        up[token] += 1e-5
        down[token] -= 1e-5
        nudge = (next_token.loss(sampling.probabilities(up, 1.0)["loud"])
                 - next_token.loss(
                     sampling.probabilities(down, 1.0)["loud"])) / 2e-5
        assert isclose(result[token], nudge, abs_tol=1e-6)
    assert grad.score_gradients({"broken": 0.75, "loud": 0.25},
                                "loud") == {"broken": 0.75, "loud": -0.75}


# ---------- sampling ----------
def test_temperature():
    cold = sampling.probabilities(sampling.SCORES, 0.5)
    warm = sampling.probabilities(sampling.SCORES, 2.0)
    assert cold["broken"] > warm["broken"]
    assert isclose(sum(warm.values()), 1)
    zero = sampling.probabilities(sampling.SCORES, 0)
    assert zero == {"broken": 1, "loud": 0, "hot": 0, "purple": 0}
    with pytest.raises(ValueError):
        sampling.probabilities(sampling.SCORES, -1)


def test_top_p():
    probs = sampling.probabilities(sampling.SCORES, 1.0)
    kept = sampling.top_p(probs, 0.9)
    assert list(kept) == ["broken", "loud", "hot"]
    assert isclose(sum(kept.values()), 1)
    assert list(sampling.top_p(probs, 0.1)) == ["broken"]
    assert len(sampling.top_p(probs, 1.0)) == 4


# ---------- memory and other numbers ----------
def test_kv_cache_size():
    one = kv_cache.kv_cache_gb(**kv_cache.LLAMA_70B, tokens=1)
    assert isclose(one * 1e9, 2 * 80 * 8 * 128 * 2)
    assert round(kv_cache.kv_cache_gb(**kv_cache.LLAMA_70B,
                                      tokens=8_000), 1) == 2.6
    assert kv_cache.kv_cache_gb(**kv_cache.LLAMA_70B, tokens=0) == 0
    with pytest.raises(ValueError):
        kv_cache.kv_cache_gb(**kv_cache.LLAMA_70B, tokens=-5)


def test_numbers_in_the_text():
    p = calc.llama_70b_parameters()
    assert p["total"] == 70_552_387_584
    assert round(p["feed_forward"] / p["total"], 2) == 0.80
    assert calc.image_tokens(1000, 1000) == 1296
    assert round(calc.answer_seconds(0.6, 0.02, 400), 2) == 8.58
    assert round(calc.answer_seconds(0.6, 0.02, 100), 2) == 2.58
    assert calc.answer_seconds(0.6, 0.02, 0) == 0
    assert 47 < calc.decode_speed_limit(70, 3350) < 48
    assert round(calc.pairs(10_000) / calc.pairs(1_000)) == 100


@pytest.mark.parametrize("name", ["attention", "calc_ch05", "gradient",
                                  "kv_cache", "next_token", "sampling",
                                  "tokens_demo"])
def test_printed_output_is_fresh(name, capsys):
    if name == "tokens_demo":
        _tokens_demo()
    importlib.import_module(name).main()
    saved = Path(__file__).parent / f"out_{name}.txt"
    assert capsys.readouterr().out == saved.read_text()
