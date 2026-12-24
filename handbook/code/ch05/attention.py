"""Attention for three tokens, computed step by step with numpy."""
import numpy as np

TOKENS = ["server", "crashed", "it"]

# One row per token, two numbers per token.
X = np.array([[1.0, 0.0],    # server
              [0.0, 1.0],    # crashed
              [1.0, 1.0]])   # it

# In a real model these three matrices are learned. Here we chose them.
W_Q = np.array([[1.0, 0.0], [1.0, 0.0]])
W_K = np.array([[2.0, 0.0], [-1.0, 1.0]])
W_V = np.array([[1.0, 0.0], [0.0, 1.0]])


# [region attention]
def softmax(scores: np.ndarray) -> np.ndarray:
    """Turn each row of scores into weights that sum to 1."""
    e = np.exp(scores - scores.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def attention(q: np.ndarray, k: np.ndarray, v: np.ndarray,
              causal: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """New token vectors and weights. Needs at least one token."""
    scores = q @ k.T / np.sqrt(k.shape[-1])
    if causal:                      # hide all later tokens
        later = np.triu(np.ones_like(scores, dtype=bool), k=1)
        scores = np.where(later, -np.inf, scores)
    weights = softmax(scores)
    return weights @ v, weights
# [end attention]


# [region multihead]
def multi_head(x: np.ndarray, w_q: np.ndarray, w_k: np.ndarray,
               w_v: np.ndarray, w_o: np.ndarray,
               heads: int) -> np.ndarray:
    """Split the vectors into heads, attend in each head, join again."""
    size = x.shape[1]
    if size % heads != 0:
        raise ValueError("vector size must be divisible by heads")
    split_q = np.split(x @ w_q, heads, axis=1)
    split_k = np.split(x @ w_k, heads, axis=1)
    split_v = np.split(x @ w_v, heads, axis=1)
    results = [attention(q, k, v)[0]
               for q, k, v in zip(split_q, split_k, split_v)]
    return np.concatenate(results, axis=1) @ w_o
# [end multihead]


class KVCache:
    """Keeps the keys and values of old tokens. One new token per step."""

    def __init__(self) -> None:
        self.keys: list[np.ndarray] = []
        self.values: list[np.ndarray] = []

    def step(self, x_new: np.ndarray) -> np.ndarray:
        """Attend from the new token only. Old rows are not recomputed."""
        self.keys.append(x_new @ W_K)
        self.values.append(x_new @ W_V)
        out, _ = attention((x_new @ W_Q)[None, :], np.array(self.keys),
                           np.array(self.values), causal=False)
        return out[0]


def show(name: str, table: np.ndarray) -> None:
    print(name)
    for token, row in zip(TOKENS, table):
        print(f"  {token:<8}" + "".join(f"{x:8.2f}" for x in row))


def main() -> None:
    q, k, v = X @ W_Q, X @ W_K, X @ W_V
    show("queries (what I look for)", q)
    show("keys (what I offer)", k)
    show("scores = q @ k.T / sqrt(2)", q @ k.T / np.sqrt(2))
    new, weights = attention(q, k, v)
    show("weights after causal mask and softmax", weights)
    show("new vectors = weights @ values", new)


if __name__ == "__main__":
    main()
