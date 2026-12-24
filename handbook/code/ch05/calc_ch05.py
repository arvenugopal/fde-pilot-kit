"""Check every calculation in the text of Chapter 05."""
from math import ceil, exp, log


def llama_70b_parameters() -> dict[str, int]:
    """Count the weights from the public config file of the model."""
    layers, size, ff, vocab = 80, 8192, 28_672, 128_256
    kv_size = 8 * 128
    attention = layers * (2 * size * size + 2 * size * kv_size)
    feed_forward = layers * 3 * size * ff
    tables = 2 * vocab * size
    return {"attention": attention, "feed_forward": feed_forward,
            "tables": tables,
            "total": attention + feed_forward + tables}


def image_tokens(width: int, height: int, patch: int = 28) -> int:
    return ceil(width / patch) * ceil(height / patch)


def answer_seconds(ttft: float, per_token: float, tokens: int) -> float:
    """First token after ttft, then one token every per_token seconds."""
    return ttft + (tokens - 1) * per_token if tokens else 0.0


def decode_speed_limit(weights_gb: float, bandwidth_gb_s: float) -> float:
    """Tokens per second for one request, if each token reads all weights."""
    return bandwidth_gb_s / weights_gb


def pairs(tokens: int) -> int:
    """Attention pairs with a causal mask, including the token itself."""
    return tokens * (tokens + 1) // 2


def main() -> None:
    p = llama_70b_parameters()
    for name, value in p.items():
        print(f"{name:<14}{value / 1e9:7.1f} billion"
              f"  {value / p['total']:6.0%}")
    print("image 1000x1000:", image_tokens(1000, 1000), "tokens")
    print("image 1000x1000, 1000 images at 2 USD per million:",
          round(image_tokens(1000, 1000) * 1000 * 2 / 1e6, 2))
    print("400 tokens:", answer_seconds(0.6, 0.02, 400))
    print("100 tokens:", answer_seconds(0.6, 0.02, 100))
    print("20 ms per token =", 1 / 0.02, "tokens per second")
    print("decode limit 70 GB at 3350 GB/s:",
          round(decode_speed_limit(70, 3350), 1), "tokens/s,",
          round(1000 / decode_speed_limit(70, 3350), 1), "ms per token")
    print("pairs 1,000:", pairs(1_000), " 10,000:", pairs(10_000),
          " factor", round(pairs(10_000) / pairs(1_000), 1))
    print("active share of gpt-oss-120b:", round(5.1 / 117, 3))
    print("70 billion weights: 16 bit", 70 * 2, "GB, 8 bit", 70, "GB,"
          " 4 bit", 35, "GB")
    print("0.99 per step, 20 steps:", round(0.99 ** 20, 3))
    print("perplexity for loss 0.69:", round(exp(0.69), 2),
          " exact for p = 0.5:", round(exp(-log(0.5)), 2))
    print("1M tokens in words, new and old tokenizer:", 555_000, 750_000,
          "ratio", round(750 / 555, 2))


if __name__ == "__main__":
    main()
