"""A tiny Prometheus registry: counters, gauges and histograms.

The text it prints is the Prometheus text format, version 0.0.4.
In a bigger service you would use the prometheus_client library.
"""

from __future__ import annotations

import threading

CONTENT_TYPE = "text/plain; version=0.0.4; charset=utf-8"


def _labels(pairs: tuple) -> str:
    if not pairs:
        return ""
    body = ",".join(f'{k}="{str(v)}"' for k, v in pairs)
    return "{" + body + "}"


class Metrics:
    def __init__(self, buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25,
                                0.5, 1.0, 2.5)):
        self._lock = threading.Lock()
        self._help: dict[str, tuple[str, str]] = {}
        self._values: dict[tuple, float] = {}
        self._hist: dict[tuple, list] = {}
        self.buckets = buckets

    def describe(self, name: str, kind: str, text: str) -> None:
        self._help[name] = (kind, text)

    def inc(self, name: str, value: float = 1.0, **labels) -> None:
        key = (name, tuple(sorted(labels.items())))
        with self._lock:
            self._values[key] = self._values.get(key, 0.0) + value

    def set(self, name: str, value: float, **labels) -> None:
        with self._lock:
            self._values[(name, tuple(sorted(labels.items())))] = value

    def observe(self, name: str, value: float, **labels) -> None:
        key = (name, tuple(sorted(labels.items())))
        with self._lock:
            h = self._hist.setdefault(
                key, [[0] * len(self.buckets), 0, 0.0])
            for i, edge in enumerate(self.buckets):
                if value <= edge:
                    h[0][i] += 1
            h[1] += 1
            h[2] += value

    def get(self, name: str, **labels) -> float:
        return self._values.get((name, tuple(sorted(labels.items()))),
                                0.0)

    def render(self) -> str:
        lines = []
        with self._lock:
            names = sorted({k[0] for k in self._values}
                           | {k[0] for k in self._hist})
            for name in names:
                kind, text = self._help.get(name, ("untyped", name))
                lines += [f"# HELP {name} {text}", f"# TYPE {name} {kind}"]
                for (n, labels), v in sorted(self._values.items()):
                    if n == name:
                        lines.append(f"{name}{_labels(labels)} {v:g}")
                for (n, labels), h in sorted(self._hist.items()):
                    if n != name:
                        continue
                    for edge, count in zip(self.buckets, h[0]):
                        lab = _labels(labels + (("le", f"{edge:g}"),))
                        lines.append(f"{name}_bucket{lab} {count}")
                    lab = _labels(labels + (("le", "+Inf"),))
                    lines.append(f"{name}_bucket{lab} {h[1]}")
                    lines.append(f"{name}_sum{_labels(labels)} {h[2]:.6f}")
                    lines.append(f"{name}_count{_labels(labels)} {h[1]}")
        return "\n".join(lines) + "\n"
