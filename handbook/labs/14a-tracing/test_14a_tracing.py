"""Tests for the tracing lab. A fake clock makes them exact."""
import pytest


def make(lab):
    clock = lab.FakeClock()
    return clock, lab.Tracer(clock)


def test_parent_child_ids_and_duration(lab):
    clock, tracer = make(lab)
    with tracer.span("root"):
        clock.advance(10)
        with tracer.span("child", k=1):
            clock.advance(25)
    child, root = tracer.spans  # children end first
    assert child.parent_id == root.span_id
    assert child.trace_id == root.trace_id
    assert root.parent_id is None
    assert child.duration_ms == 25
    assert root.duration_ms == 35
    assert child.attributes == {"k": 1}


def test_new_root_gets_new_trace(lab):
    clock, tracer = make(lab)
    with tracer.span("a"):
        pass
    with tracer.span("b"):
        pass
    assert tracer.spans[0].trace_id != tracer.spans[1].trace_id


def test_error_marks_span(lab):
    clock, tracer = make(lab)
    with pytest.raises(ValueError):
        with tracer.span("boom"):
            raise ValueError("x")
    assert tracer.spans[0].status == "error"
    assert tracer.spans[0].attributes["error.type"] == "ValueError"


def test_percentile_nearest_rank(lab):
    values = list(range(1, 101))
    assert lab.percentile(values, 50) == 50
    assert lab.percentile(values, 95) == 95
    assert lab.percentile(values, 99) == 99
    assert lab.percentile([7, 1, 3], 50) == 3
    assert lab.percentile([5], 99) == 5


def test_percentile_empty_raises(lab):
    with pytest.raises(ValueError):
        lab.percentile([], 50)


def test_mean_hides_the_tail(lab):
    values = [100] * 95 + [5000] * 5
    assert lab.percentile(values, 50) == 100
    assert lab.percentile(values, 99) == 5000


def test_trace_tree(lab):
    clock, tracer = make(lab)
    with tracer.span("rag.request"):
        with tracer.span("retrieve"):
            clock.advance(40)
        with tracer.span("chat"):
            clock.advance(300)
    assert lab.trace_tree(tracer.spans) == (
        "rag.request  340 ms\n  retrieve  40 ms\n  chat  300 ms")


def test_redact_masks_pii(lab):
    attrs = {"q": "Mail tan.wei@example.com or call +65 9123 4567",
             "id": "My NRIC is S1234567D", "my": "+60 12-345 6789",
             "gen_ai.request.model": "fake-8b",
             "gen_ai.usage.input_tokens": 900}
    clean = lab.redact(attrs)
    assert clean["q"] == "Mail [EMAIL] or call [PHONE]"
    assert clean["id"] == "My NRIC is [ID]"
    assert clean["my"] == "[PHONE]"
    assert clean["gen_ai.request.model"] == "fake-8b"
    assert clean["gen_ai.usage.input_tokens"] == 900


def test_redact_drops_content_and_keys(lab):
    clean = lab.redact({"gen_ai.input.messages": "secret prompt",
                        "api_key": "sk-123"})
    assert set(clean.values()) == {"[not logged]"}


def test_redact_does_not_change_input(lab):
    attrs = {"q": "a@b.co"}
    lab.redact(attrs)
    assert attrs == {"q": "a@b.co"}


def test_fake_rag_has_genai_attributes(lab):
    clock, tracer = make(lab)
    lab.fake_rag("How do I return a bike?", tracer, clock)
    chat = [s for s in tracer.spans if s.name == "chat fake-8b"][0]
    assert chat.attributes["gen_ai.request.model"] == "fake-8b"
    assert chat.attributes["gen_ai.usage.input_tokens"] == 912
    assert len(tracer.spans) == 3


def test_sampling_keeps_errors(lab):
    clock, tracer = make(lab)
    with pytest.raises(TimeoutError):
        lab.fake_rag("x", tracer, clock, fail=True)
    tid = tracer.spans[0].trace_id
    assert lab.keep_trace(tid, tracer.spans, rate=0.0) is True
