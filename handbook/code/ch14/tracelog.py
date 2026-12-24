"""A small trace logger. One JSON line for each finished span."""
import hashlib
import hmac
import json
import secrets
import time
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager, suppress
from contextvars import ContextVar
from dataclasses import asdict, dataclass, field
from typing import Any

# [region span]
# Text from users and tools. We do not log it by default.
CONTENT_KEYS = {
    "gen_ai.system_instructions", "gen_ai.input.messages",
    "gen_ai.output.messages", "gen_ai.tool.call.arguments",
    "gen_ai.tool.call.result", "gen_ai.retrieval.query.text",
    "gen_ai.retrieval.documents", "gen_ai.prompt.variables",
    "gen_ai.tool.definitions", "gen_ai.memory.records",
}


@dataclass
class Span:
    trace_id: str  # the same for the whole request
    span_id: str
    parent_id: str | None
    name: str
    start_unix_s: float
    duration_ms: float = 0
    status: str = "ok"
    attributes: dict[str, Any] = field(default_factory=dict)


_current: ContextVar[Span | None] = ContextVar("current_span", default=None)
# [end span]


# [region tracer]
class Tracer:
    def __init__(self, write: Callable[[str], None],
                 keep_content: bool = False,
                 clock: Callable[[], float] = time.perf_counter) -> None:
        self._write = write
        self._keep_content = keep_content
        self._clock = clock

    @contextmanager
    def span(self, name: str,
             attributes: Mapping[str, Any] | None = None) -> Iterator[Span]:
        parent = _current.get()
        span = Span(
            trace_id=parent.trace_id if parent else secrets.token_hex(16),
            span_id=secrets.token_hex(8),
            parent_id=parent.span_id if parent else None,
            name=name, start_unix_s=time.time(),
            attributes=dict(attributes or {}))
        token, begin = _current.set(span), self._clock()
        try:
            yield span
        except BaseException as error:
            span.status = "error"
            span.attributes["error.type"] = type(error).__name__
            raise
        finally:
            span.duration_ms = round((self._clock() - begin) * 1000, 1)
            if not self._keep_content:
                for key in CONTENT_KEYS & span.attributes.keys():
                    span.attributes[key] = "[not logged]"
            self._write(json.dumps(asdict(span), ensure_ascii=False,
                                   default=str))
            with suppress(ValueError):  # a stream closed by another task
                _current.reset(token)
# [end tracer]


# [region helpers]
def pseudonym(user_id: str, secret: bytes) -> str:
    """Same user, same code. Without the secret nobody can test names."""
    return hmac.new(secret, user_id.encode(), hashlib.sha256).hexdigest()[:16]


@dataclass(frozen=True)
class Price:  # US dollars for one million tokens
    input: float
    cached_input: float
    output: float


def cost_usd(price: Price, input_tokens: int, cached_tokens: int,
             output_tokens: int) -> float:
    """input_tokens includes the cached ones."""
    if not 0 <= cached_tokens <= input_tokens or output_tokens < 0:
        raise ValueError("token counts do not fit")
    fresh = input_tokens - cached_tokens
    return (fresh * price.input + cached_tokens * price.cached_input
            + output_tokens * price.output) / 1_000_000
# [end helpers]


def tree(lines: list[str]) -> str:
    """Show the spans of one trace as a tree."""
    spans = [json.loads(line) for line in lines]
    rows: list[str] = []

    def add(parent_id: str | None, depth: int) -> None:
        children = [s for s in spans if s["parent_id"] == parent_id]
        for span in sorted(children, key=lambda s: s["start_unix_s"]):
            left = "  " * depth + span["name"]
            facts = span["attributes"]
            note = ""
            if "gen_ai.usage.input_tokens" in facts:
                note = (f"in {facts['gen_ai.usage.input_tokens']}, out "
                        f"{facts['gen_ai.usage.output_tokens']}, "
                        f"${facts['app.cost_usd']:.4f}")
            if span["status"] == "error":
                note = facts["error.type"]
            rows.append(f"{left:<38}{span['duration_ms']:>7.0f} ms  {note}"
                        .rstrip())
            add(span["span_id"], depth + 1)
    add(None, 0)
    return "\n".join(rows)
