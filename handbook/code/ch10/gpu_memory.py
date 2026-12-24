"""How much GPU memory does a model need?"""
from math import ceil


# [region gpu]
def weights_gb(parameters_billion: float, bits: float) -> float:
    """One billion parameters with 8 bits are 1 GB."""
    return parameters_billion * bits / 8


def gpus_needed(weights: float, kv_cache: float,
                gpu_gb: float = 80, usable: float = 0.9) -> int:
    """Smallest number of GPUs. We keep 10% free for other data."""
    return ceil((weights + kv_cache) / (gpu_gb * usable))
# [end gpu]


KV_32_USERS = 83.9        # Llama 3.1 70B, 32 x 8,000 tokens, Chapter 5


def main() -> None:
    print(f"{'70 billion parameters':<24}{'weights':>9}{'KV cache':>10}"
          f"{'sum':>8}{'80 GB GPUs':>12}")
    for bits in (16, 8, 4):
        w = weights_gb(70, bits)
        print(f"{f'{bits} bits per weight':<24}{w:>6.0f} GB"
              f"{KV_32_USERS:>7.0f} GB{w + KV_32_USERS:>5.0f} GB"
              f"{gpus_needed(w, KV_32_USERS):>12}")


if __name__ == "__main__":
    main()
