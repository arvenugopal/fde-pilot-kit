"""One agent run with a fake model and fake tools, with full tracing."""
from collections.abc import Callable

from tracelog import Price, Tracer, cost_usd, pseudonym

PRICE = Price(input=2.0, cached_input=0.2, output=10.0)  # invented


class StepClock:
    """A fake clock, so the example always shows the same times."""

    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


# [region demo]
def model_call(tracer: Tracer, work: Callable[[float], None],
               seconds: float, tokens: tuple[int, int, int]) -> None:
    all_input, cached, output = tokens
    facts = {
        "gen_ai.operation.name": "chat",
        "gen_ai.provider.name": "example",
        "gen_ai.request.model": "model-a",
        "gen_ai.prompt.name": "triage",
        "gen_ai.prompt.version": "v7",
    }
    with tracer.span("chat model-a", facts) as span:
        work(seconds)  # the real call to the model goes here
        span.attributes |= {
            "gen_ai.response.model": "model-a-2026-10-01",
            "gen_ai.usage.input_tokens": all_input,
            "gen_ai.usage.cache_read.input_tokens": cached,
            "gen_ai.usage.output_tokens": output,
            "app.cost_usd": cost_usd(PRICE, *tokens),
        }
# [end demo]


def run_agent(write: Callable[[str], None]) -> None:
    clock = StepClock()
    tracer = Tracer(write, clock=clock)

    def work(seconds: float) -> None:
        clock.now += seconds

    user = pseudonym("lena@example.com", b"demo secret")
    with tracer.span("invoke_agent triage", {
            "gen_ai.operation.name": "invoke_agent",
            "gen_ai.agent.name": "triage",
            "app.user": user, "app.release": "canary"}) as root:
        with tracer.span("retrieval", {
                "gen_ai.operation.name": "retrieval",
                "gen_ai.retrieval.top_k": 8, "app.documents_found": 8}):
            work(0.31)
        model_call(tracer, work, 2.4, (6200, 5000, 180))
        try:
            with tracer.span("execute_tool find_customer", {
                    "gen_ai.operation.name": "execute_tool",
                    "gen_ai.tool.name": "find_customer",
                    "gen_ai.tool.call.arguments": '{"name": "Lena"}',
                    "app.attempt": 1}):
                work(5.0)
                raise TimeoutError
        except TimeoutError:
            work(0.4)  # back-off
        with tracer.span("execute_tool find_customer", {
                "gen_ai.operation.name": "execute_tool",
                "gen_ai.tool.name": "find_customer", "app.attempt": 2}):
            work(0.62)
        model_call(tracer, work, 3.1, (7100, 5000, 420))
        root.attributes["app.steps"] = 5


if __name__ == "__main__":
    from pathlib import Path

    from tracelog import tree
    lines: list[str] = []
    run_agent(lines.append)
    Path(__file__).with_name("out_trace.txt").write_text(tree(lines) + "\n")
    print(tree(lines))
