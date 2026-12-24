"""How much memory the KV cache needs."""


# [region kv]
def kv_cache_gb(layers: int, kv_heads: int, head_size: int,
                tokens: int, requests: int = 1,
                bytes_per_number: float = 2) -> float:
    """Memory for keys and values, in GB (1 GB = 10**9 bytes)."""
    if tokens < 0 or requests < 0:
        raise ValueError("tokens and requests must not be negative")
    numbers_per_token = 2 * layers * kv_heads * head_size  # 2 = K and V
    total = numbers_per_token * tokens * requests * bytes_per_number
    return total / 1e9
# [end kv]


LLAMA_70B = {"layers": 80, "kv_heads": 8, "head_size": 128}


def main() -> None:
    per_token = kv_cache_gb(**LLAMA_70B, tokens=1) * 1e6
    print(f"one token:                       {per_token:8.1f} KB")
    for tokens, requests in ((8_000, 1), (8_000, 32), (100_000, 1)):
        gb = kv_cache_gb(**LLAMA_70B, tokens=tokens, requests=requests)
        print(f"{tokens:>7,} tokens x {requests:>2} requests:"
              f"    {gb:8.1f} GB")
    old = kv_cache_gb(80, 64, 128, tokens=8_000)
    print(f"  8,000 tokens, 64 key-value heads:{old:6.1f} GB")


if __name__ == "__main__":
    main()
