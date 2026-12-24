"""Choose an alarm threshold by cost, not by accuracy."""
from collections.abc import Sequence


# [region threshold]
def threshold_table(
    scores: Sequence[float], urgent: Sequence[bool],
    thresholds: Sequence[float],
    cost_miss: float, cost_false_alarm: float,
) -> list[dict]:
    """A message with score >= threshold goes to the urgent queue."""
    if len(scores) != len(urgent):
        raise ValueError("one label per score")
    rows = []
    for t in thresholds:
        tp = sum(u and s >= t for s, u in zip(scores, urgent))
        fp = sum(not u and s >= t for s, u in zip(scores, urgent))
        fn = sum(urgent) - tp
        rows.append({
            "threshold": t, "tp": tp, "fp": fp, "fn": fn,
            "precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn) if tp + fn else None,
            "f1": 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None,
            "cost": fn * cost_miss + fp * cost_false_alarm,
        })
    return rows
# [end threshold]


def demo_data() -> tuple[list[float], list[bool]]:
    """1,000 invented messages, 50 of them urgent."""
    steps = [0.95, 0.80, 0.60, 0.40, 0.20, 0.05]
    urgent = [28, 9, 6, 4, 2, 1]
    normal = [4, 10, 27, 77, 302, 530]
    scores: list[float] = []
    labels: list[bool] = []
    for s, u, m in zip(steps, urgent, normal):
        scores += [s] * (u + m)
        labels += [True] * u + [False] * m
    return scores, labels


if __name__ == "__main__":
    s, u = demo_data()
    print("threshold found missed false-alarms precision recall"
          "   F1   cost")
    for r in threshold_table(s, u, [0.9, 0.7, 0.5, 0.3, 0.1], 400, 6):
        print(f"{r['threshold']:>9}{r['tp']:>6}{r['fn']:>7}{r['fp']:>13}"
              f"{r['precision']:>10.0%}{r['recall']:>7.0%}"
              f"{r['f1']:>5.2f}{r['cost']:>7,.0f}")
