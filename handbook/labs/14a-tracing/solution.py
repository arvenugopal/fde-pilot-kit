"""A tiny tracer, percentiles and redaction, on a fake RAG pipeline.

    python3 handbook/labs/14a-tracing/solution.py

Everything uses a fake clock, so the output is the same on every run.
Attribute names follow the OpenTelemetry GenAI conventions
(gen_ai.request.model, gen_ai.usage.input_tokens, ...).
"""
import hashlib
import math
import random
import re
from contextlib import contextmanager
from dataclasses import dataclass, field


class FakeClock:
    """A clock you move by hand. Times are in milliseconds."""

    def __init__(self, start_ms=0.0):
        self.now_ms = start_ms

    def now(self):
        return self.now_ms

    def advance(self, ms):
        self.now_ms += ms


@dataclass
class Span:
    trace_id: str
    span_id: str
    parent_id: str | None
    name: str
    start_ms: float
    end_ms: float | None = None
    attributes: dict = field(default_factory=dict)
    status: str = "ok"

    @property
    def duration_ms(self):
        return self.end_ms - self.start_ms

    def set(self, key, value):
        self.attributes[key] = value


# [region tracer]
class Tracer:
    """Spans as context managers. The open spans form a stack."""

    def __init__(self, clock):
        self.clock = clock
        self.spans = []
        self._stack = []
        self._next = 0

    def _new_id(self, prefix):
        self._next += 1
        return f"{prefix}{self._next:03d}"

    @contextmanager
    def span(self, name, **attributes):
        parent = self._stack[-1] if self._stack else None
        trace_id = parent.trace_id if parent else self._new_id("t")
        span = Span(trace_id, self._new_id("s"),
                    parent.span_id if parent else None,
                    name, self.clock.now(), attributes=dict(attributes))
        self._stack.append(span)
        try:
            yield span
        except Exception as exc:
            span.status = "error"
            span.set("error.type", type(exc).__name__)
            raise
        finally:
            span.end_ms = self.clock.now()
            self._stack.pop()
            self.spans.append(span)
# [end tracer]


# [region percentile]
def percentile(values, p):
    """Nearest-rank percentile: the smallest value with at least p%
    of the values at or below it."""
    if not values:
        raise ValueError("no values")
    ordered = sorted(values)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return ordered[rank - 1]
# [end percentile]


# [region tree]
def trace_tree(spans):
    """Draw one trace as an indented tree, parents first."""
    children = {}
    for s in spans:
        children.setdefault(s.parent_id, []).append(s)
    lines = []

    def walk(parent_id, depth):
        for s in sorted(children.get(parent_id, []),
                        key=lambda x: x.start_ms):
            mark = "" if s.status == "ok" else "  [ERROR]"
            lines.append(f"{'  ' * depth}{s.name}  "
                         f"{s.duration_ms:.0f} ms{mark}")
            walk(s.span_id, depth + 1)

    walk(None, 0)
    return "\n".join(lines)
# [end tree]


# [region redact]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
NRIC = re.compile(r"\b[STFGM]\d{7}[A-Z]\b", re.I)
PHONE = re.compile(r"(?<!\w)(?:\+?6[05][ -]?)?[689]\d{3}[ -]?\d{4}\b"
                   r"|(?<!\w)\+?60[ -]?1\d[ -]?\d{3,4}[ -]?\d{4}\b")
NEVER_LOG = {"gen_ai.input.messages", "gen_ai.output.messages",
             "gen_ai.system_instructions", "http.request.header."
             "authorization", "api_key", "password"}


def redact_text(text):
    text = EMAIL.sub("[EMAIL]", text)
    text = NRIC.sub("[ID]", text)
    return PHONE.sub("[PHONE]", text)


def redact(attributes):
    """Copy the attributes. Drop content keys, mask PII in strings."""
    clean = {}
    for key, value in attributes.items():
        if key.lower() in NEVER_LOG:
            clean[key] = "[not logged]"
        elif isinstance(value, str):
            clean[key] = redact_text(value)
        else:
            clean[key] = value
    return clean
# [end redact]


# [region sampling]
def keep_trace(trace_id, spans, rate):
    """Tail sampling: keep all errors and slow traces, and a fixed
    share of the rest. The hash makes the choice repeatable."""
    if any(s.status == "error" for s in spans):
        return True
    root = [s for s in spans if s.parent_id is None][0]
    if root.duration_ms > 2000:
        return True
    bucket = int(hashlib.sha256(trace_id.encode()).hexdigest(), 16)
    return (bucket % 10_000) < rate * 10_000
# [end sampling]


# [region rag]
def fake_rag(question, tracer, clock, fail=False, queue_ms=0.0):
    """Search, then a model call. `queue_ms` is time spent waiting
    for a free model slot."""
    with tracer.span("rag.request", user_question=question) as root:
        with tracer.span("retrieve", **{"db.system": "faiss",
                                        "rag.top_k": 5}):
            clock.advance(40 + 3 * len(question.split()))
        with tracer.span("chat fake-8b", **{
                "gen_ai.operation.name": "chat",
                "gen_ai.provider.name": "fake",
                "gen_ai.request.model": "fake-8b",
                "gen_ai.input.messages": question}) as call:
            if fail:
                clock.advance(5000)
                raise TimeoutError("model did not answer")
            words = len(question.split())
            clock.advance(300 + 25 * words + queue_ms)
            call.set("gen_ai.response.model", "fake-8b-2026-12")
            call.set("gen_ai.usage.input_tokens", 900 + 2 * words)
            call.set("gen_ai.usage.output_tokens", 60 + words)
        root.set("rag.sources", 3)
    return "answer"
# [end rag]


QUESTIONS = [
    "How do I return a bike?",
    "My email is tan.wei@example.com, where is order 4471?",
    "Call me on +65 9123 4567 about my S1234567D account",
    "What is the warranty?",
    "Can I change the delivery address for my order to Jurong West?",
] * 20


def main():
    clock = FakeClock()
    tracer = Tracer(clock)
    rng = random.Random(7)
    for q in QUESTIONS:
        wait = rng.expovariate(1 / 80)
        if rng.random() < 0.04:
            wait += 1800  # a few requests wait in a full queue
        fake_rag(q, tracer, clock, queue_ms=round(wait))
        clock.advance(100)
    try:
        fake_rag("Repair status?", tracer, clock, fail=True)
    except TimeoutError:
        pass

    roots = [s for s in tracer.spans if s.parent_id is None]
    ok_ms = [s.duration_ms for s in roots if s.status == "ok"]
    print(f"{len(roots)} traces, {len(tracer.spans)} spans")
    for p in (50, 95, 99):
        print(f"p{p}: {percentile(ok_ms, p):.0f} ms")
    print(f"mean: {sum(ok_ms) / len(ok_ms):.0f} ms")

    first = [s for s in tracer.spans if s.trace_id == roots[1].trace_id]
    print("\nTrace of request 2:")
    print(trace_tree(first))
    print("\nRedacted attributes of request 2:")
    call = [s for s in first if s.name.startswith("chat")][0]
    for span in (roots[1], call):
        for key, value in redact(span.attributes).items():
            print(f"  {key} = {value}")

    failed = [s for s in tracer.spans if s.trace_id == roots[-1].trace_id]
    print("\nTrace of the failed request:")
    print(trace_tree(failed))

    kept = 0
    for r in roots:
        spans = [s for s in tracer.spans if s.trace_id == r.trace_id]
        kept += keep_trace(r.trace_id, spans, rate=0.10)
    slow = sum(r.duration_ms > 2000 and r.status == "ok" for r in roots)
    errors = sum(r.status == "error" for r in roots)
    print(f"\nKept {kept} of {len(roots)} traces at a 10% sample rate")
    print(f"  always kept: {errors} error, {slow} slow")


if __name__ == "__main__":
    main()
