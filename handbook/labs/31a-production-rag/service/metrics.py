"""Counters and histograms in the Prometheus text format."""

from __future__ import annotations

import threading
from collections import defaultdict


def _labels(pairs: tuple) -> str:
    if not pairs:
        return ""
    inner = ",".join(f'{k}="{v}"' for k, v in pairs)
    return "{" + inner + "}"


class Counter:
    def __init__(self, name: str, help_text: str) -> None:
        self.name, self.help = name, help_text
        self.values: dict[tuple, float] = defaultdict(float)
        self.lock = threading.Lock()

    def inc(self, amount: float = 1.0, **labels) -> None:
        with self.lock:
            self.values[tuple(sorted(labels.items()))] += amount

    def get(self, **labels) -> float:
        return self.values.get(tuple(sorted(labels.items())), 0.0)

    def render(self) -> list[str]:
        out = [f"# HELP {self.name} {self.help}",
               f"# TYPE {self.name} counter"]
        for key, value in sorted(self.values.items()):
            out.append(f"{self.name}{_labels(key)} {value:g}")
        return out


# [region histogram]
class Histogram:
    def __init__(self, name: str, help_text: str,
                 buckets=(0.005, 0.01, 0.05, 0.1, 0.5, 1, 5)) -> None:
        self.name, self.help = name, help_text
        self.buckets = tuple(sorted(buckets))
        self.counts = [0] * len(self.buckets)
        self.total = 0
        self.sum = 0.0
        self.lock = threading.Lock()

    def observe(self, value: float) -> None:
        with self.lock:
            self.total += 1
            self.sum += value
            for i, upper in enumerate(self.buckets):
                if value <= upper:
                    self.counts[i] += 1    # buckets are cumulative

    def render(self) -> list[str]:
        out = [f"# HELP {self.name} {self.help}",
               f"# TYPE {self.name} histogram"]
        for upper, count in zip(self.buckets, self.counts):
            out.append(f'{self.name}_bucket{{le="{upper:g}"}} {count}')
        out.append(f'{self.name}_bucket{{le="+Inf"}} {self.total}')
        out.append(f"{self.name}_sum {self.sum:.6f}")
        out.append(f"{self.name}_count {self.total}")
        return out
# [end histogram]


class Registry:
    def __init__(self) -> None:
        self.items: list = []

    def counter(self, name: str, help_text: str) -> Counter:
        self.items.append(Counter(name, help_text))
        return self.items[-1]

    def histogram(self, name: str, help_text: str, **kw) -> Histogram:
        self.items.append(Histogram(name, help_text, **kw))
        return self.items[-1]

    def render(self) -> str:
        lines: list[str] = []
        for item in self.items:
            lines.extend(item.render())
        return "\n".join(lines) + "\n"
