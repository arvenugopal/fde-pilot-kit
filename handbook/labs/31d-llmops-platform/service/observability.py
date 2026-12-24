"""Lab 4: logs, traces, metrics and reports.

Logs: one JSON line per request. No prompt text by default.
Traces: W3C traceparent in and out, spans kept in memory.
Metrics: Prometheus text format, version 0.0.4.
"""

from __future__ import annotations

import json
import logging
import math
import re
import secrets
import sys
import threading
import time
from collections import OrderedDict, defaultdict, deque

CONTENT_TYPE = "text/plain; version=0.0.4; charset=utf-8"
TRACEPARENT = re.compile(r"^00-([0-9a-f]{32})-([0-9a-f]{16})-[0-9a-f]{2}$")


# -- logs ------------------------------------------------------------------
class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        data = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S",
                                    time.gmtime(record.created)) + "Z",
                "level": record.levelname.lower(), "msg": record.getMessage()}
        data.update(getattr(record, "fields", {}))
        return json.dumps(data, sort_keys=True)


def get_logger(name: str = "gateway", level: str = "INFO"):
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
        logger.propagate = False
    logger.setLevel(level)
    return logger


# -- traces ----------------------------------------------------------------
class Span:
    def __init__(self, tracer, name, trace_id, parent_id, attrs):
        self.tracer, self.name = tracer, name
        self.trace_id, self.parent_id = trace_id, parent_id
        self.span_id = tracer.new_id(16)
        self.seq = tracer.next_seq()
        self.attrs = dict(attrs or {})
        self.start = tracer.clock.now()
        self.end = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.end = self.tracer.clock.now()
        self.tracer.store(self)
        return False

    def as_dict(self) -> dict:
        return {"name": self.name, "span_id": self.span_id,
                "parent_id": self.parent_id,
                "ms": round((self.end - self.start) * 1000, 1),
                "attrs": self.attrs}


class NullSpan:
    attrs: dict = {}

    def __enter__(self):
        self.attrs = {}
        return self

    def __exit__(self, *exc):
        return False


class Tracer:
    """Keeps the last `keep` traces. Export them to a real backend
    (Jaeger, Tempo, a cloud trace service) with OpenTelemetry later."""

    def __init__(self, clock, keep: int = 500, seed: int | None = None):
        self.clock, self.keep = clock, keep
        self.traces: OrderedDict[str, list] = OrderedDict()
        self.lock = threading.Lock()
        self._n = 0
        self._seed = seed

    def new_id(self, length: int) -> str:
        if self._seed is None:
            return secrets.token_hex(length // 2)
        with self.lock:                 # repeatable ids for the demo
            self._n += 1
            return f"{self._seed:04x}{self._n:0{length - 4}x}"

    def next_seq(self) -> int:
        with self.lock:
            self._seq = getattr(self, "_seq", 0) + 1
            return self._seq

    def start_trace(self, traceparent: str | None):
        """Continue the caller's trace if it sent a valid header."""
        m = TRACEPARENT.match(traceparent or "")
        if m and set(m.group(1)) != {"0"}:
            return m.group(1), m.group(2)
        return self.new_id(32), None

    def span(self, name, parent, attrs=None) -> Span:
        if isinstance(parent, Span):
            return Span(self, name, parent.trace_id, parent.span_id,
                        attrs)
        trace_id, parent_id = parent
        return Span(self, name, trace_id, parent_id, attrs)

    def store(self, span: Span) -> None:
        with self.lock:
            self.traces.setdefault(span.trace_id, []).append(span)
            self.traces.move_to_end(span.trace_id)
            while len(self.traces) > self.keep:
                self.traces.popitem(last=False)

    def get(self, trace_id: str) -> list[dict]:
        with self.lock:
            spans = list(self.traces.get(trace_id, []))
        return [s.as_dict() for s in sorted(spans, key=lambda s: s.seq)]


def traceparent(span: Span) -> str:
    return f"00-{span.trace_id}-{span.span_id}-01"


# -- metrics ---------------------------------------------------------------
def _labels(pairs) -> str:
    if not pairs:
        return ""
    return "{" + ",".join(f'{k}="{v}"' for k, v in pairs) + "}"


class Metrics:
    def __init__(self, buckets=(0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10)):
        self.lock = threading.Lock()
        self.help: dict[str, tuple[str, str]] = {}
        self.values: dict[tuple, float] = {}
        self.hist: dict[tuple, list] = {}
        self.buckets = buckets

    def describe(self, name, kind, text):
        self.help[name] = (kind, text)

    def inc(self, name, value=1.0, **labels):
        key = (name, tuple(sorted(labels.items())))
        with self.lock:
            self.values[key] = self.values.get(key, 0.0) + value

    def set(self, name, value, **labels):
        with self.lock:
            self.values[(name, tuple(sorted(labels.items())))] = value

    def observe(self, name, value, **labels):
        key = (name, tuple(sorted(labels.items())))
        with self.lock:
            h = self.hist.setdefault(key, [[0] * len(self.buckets), 0, 0])
            for i, edge in enumerate(self.buckets):
                if value <= edge:
                    h[0][i] += 1
            h[1] += 1
            h[2] += value

    def render(self) -> str:
        out = []
        with self.lock:
            names = sorted({k[0] for k in self.values}
                           | {k[0] for k in self.hist})
            for name in names:
                kind, text = self.help.get(name, ("untyped", name))
                out += [f"# HELP {name} {text}", f"# TYPE {name} {kind}"]
                for (n, lab), v in sorted(self.values.items()):
                    if n == name:
                        out.append(f"{name}{_labels(lab)} {v:.6g}")
                for (n, lab), h in sorted(self.hist.items()):
                    if n != name:
                        continue
                    for edge, c in zip(self.buckets, h[0]):
                        le = _labels(lab + (("le", f"{edge:g}"),))
                        out.append(f"{name}_bucket{le} {c}")
                    le = _labels(lab + (("le", "+Inf"),))
                    out.append(f"{name}_bucket{le} {h[1]}")
                    out.append(f"{name}_sum{_labels(lab)} {h[2]:.6f}")
                    out.append(f"{name}_count{_labels(lab)} {h[1]}")
        return "\n".join(out) + "\n"


# -- reports ---------------------------------------------------------------
# [region percentile]
def percentile(values: list[float], p: float) -> float:
    """Nearest-rank percentile: the smallest value with p% at or below."""
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return ordered[rank - 1]
# [end percentile]


class RequestLog:
    """The last `keep` request records, for reports and SLO checks."""

    def __init__(self, keep: int = 10_000):
        self.rows: deque = deque(maxlen=keep)
        self.lock = threading.Lock()

    def add(self, row: dict) -> None:
        with self.lock:
            self.rows.append(row)

    def all(self) -> list[dict]:
        with self.lock:
            return list(self.rows)


def cost_report(rows: list[dict]) -> list[dict]:
    by_team = defaultdict(list)
    for r in rows:
        by_team[r["team"]].append(r)
    out = []
    for team, rs in sorted(by_team.items()):
        ok = [r for r in rs if r["status"] == 200]
        lat = [r["latency_ms"] for r in ok]
        out.append({
            "team": team, "requests": len(rs),
            "errors": sum(r["status"] >= 500 for r in rs),
            "rejected": sum(400 <= r["status"] < 500 for r in rs),
            "cache_hits": sum(r.get("cache") == "hit" for r in rs),
            "tokens": sum(r.get("tokens_in", 0) + r.get("tokens_out", 0)
                          for r in rs),
            "cost_usd": round(sum(r.get("cost_usd", 0) for r in rs), 6),
            "p50_ms": percentile(lat, 50), "p95_ms": percentile(lat, 95),
        })
    return out


# [region slo]
def slo_report(rows: list[dict], target: float = 0.995,
               latency_ms: float = 2500, latency_pct: float = 95):
    """Availability counts only the gateway's own failures (5xx).

    A 429 is the gateway doing its job, so it is not an error here.
    """
    served = [r for r in rows if r["status"] < 400 or r["status"] >= 500]
    good = sum(r["status"] < 500 for r in served)
    availability = good / len(served) if served else 1.0
    allowed_bad = (1 - target) * len(served)
    bad = len(served) - good
    lat = [r["latency_ms"] for r in rows if r["status"] == 200]
    p = percentile(lat, latency_pct)
    return {"requests": len(served), "availability": availability,
            "target": target, "error_budget_left":
            1 - bad / allowed_bad if allowed_bad else 1.0,
            f"p{latency_pct:g}_ms": p, "latency_ok": p <= latency_ms}
# [end slo]
