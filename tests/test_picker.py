from conftest import ScriptedLLM

from fdekit import picker
from fdekit.llm import factory


class GoodFake(ScriptedLLM):
    def complete(self, system, messages, *, json_mode=False):
        # answer by echoing the top passage, citing [1]
        ctx = messages[-1]["content"].split("[1] ", 1)[1].split("\n\n[2]")[0]
        self.replies = [ctx[:300] + " [1]"]
        return super().complete(system, messages, json_mode=json_mode)


def test_picker_ranks_and_reports_unavailable(demo, monkeypatch):
    monkeypatch.setitem(factory.PROVIDERS, "fake", GoodFake)
    cands = [
        {"provider": "baseline", "name": "extractive"},
        {"provider": "fake", "name": "pricey", "price_in_per_mtok": 50, "price_out_per_mtok": 100},
        {"provider": "ollama", "name": "missing-model", "base_url": "http://127.0.0.1:9"},
        {"provider": "openai", "name": "gpt-x", "api_key_env": "FDE_TEST_NO_SUCH_KEY"},
    ]
    result = picker.pick(demo, cands)
    by = {r.label: r for r in result.rows}
    assert by["ollama:missing-model"].status == "unavailable"
    assert by["openai:gpt-x"].status == "unavailable" and "FDE_TEST_NO_SUCH_KEY" in by["openai:gpt-x"].note
    assert by["fake:pricey"].monthly_cost > 0
    assert result.recommended == "baseline:extractive"
    md = result.markdown()
    assert "Recommendation" in md and "unavailable" in md


def test_local_only_excludes_hosted(demo):
    demo.raw["picker"]["local_only"] = True
    result = picker.pick(
        demo, [{"provider": "openai", "name": "gpt-x"}, {"provider": "baseline", "name": "extractive"}]
    )
    assert {r.label: r.status for r in result.rows}["openai:gpt-x"] == "excluded"


def test_no_candidate_meets_limits(demo):
    demo.raw["picker"]["min_quality"] = 1.01
    result = picker.pick(demo, [{"provider": "baseline", "name": "extractive"}])
    assert result.recommended is None and "No candidate" in result.reason


def test_monthly_requests():
    class P(dict):
        pass

    p = P(business={"users": 300, "tasks_per_user_per_month": 4, "adoption_rate": 0.5})
    assert picker.monthly_requests(p) == 600
