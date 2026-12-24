"""Gradient descent for a model with one single weight."""


# [region step]
def train_step(weight: float, x: float, target: float,
               learning_rate: float) -> tuple[float, float, float]:
    """Return the new weight, the loss and the gradient."""
    prediction = weight * x             # forward: input to loss
    error = prediction - target
    loss = error ** 2

    error_gradient = 2 * error          # backward: loss to weight
    gradient = error_gradient * x
    return weight - learning_rate * gradient, loss, gradient
# [end step]


def score_gradients(probabilities: dict[str, float],
                    right: str) -> dict[str, float]:
    """Softmax with cross-entropy: probability minus target (0 or 1)."""
    return {token: p - (1.0 if token == right else 0.0)
            for token, p in probabilities.items()}


def main() -> None:
    for rate in (0.1, 0.3):
        print(f"learning rate {rate}")
        print("  step  weight    loss  gradient  new weight")
        weight = 0.0
        for step in range(1, 5):
            new, loss, gradient = train_step(weight, 2.0, 6.0, rate)
            print(f"  {step:>4}{weight:>8.2f}{loss:>8.2f}"
                  f"{gradient:>10.2f}{new:>12.2f}")
            weight = new


if __name__ == "__main__":
    main()
