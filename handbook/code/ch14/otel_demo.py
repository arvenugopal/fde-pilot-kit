"""The same idea with the OpenTelemetry Python library."""
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (SimpleSpanProcessor,
                                            SpanExporter)


def make_tracer(exporter: SpanExporter) -> trace.Tracer:
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    return provider.get_tracer("policy-assistant")


# [region otel]
def traced_chat(tracer: trace.Tracer) -> None:
    with tracer.start_as_current_span(
            "chat model-a", kind=trace.SpanKind.CLIENT) as span:
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.provider.name", "example")
        span.set_attribute("gen_ai.request.model", "model-a")
        span.set_attribute("gen_ai.prompt.version", "v7")
        # ... call the model here, then add what it reports:
        span.set_attribute("gen_ai.usage.input_tokens", 6200)
        span.set_attribute("gen_ai.usage.output_tokens", 180)
# [end otel]
