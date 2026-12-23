import json
import shutil
from pathlib import Path

import pytest
import yaml
from conftest import load_module

from fdekit.config import load
from fdekit.evals.graders import grade
from fdekit.scaffold import create

HERE = Path(__file__).resolve().parents[1]


@pytest.fixture
def agent(tmp_path):
    root = tmp_path / "outdoor"
    create("support", root)
    shutil.copy(HERE / "data" / "orders.json", root / "orders.json")
    mod = load_module(HERE, "agent")
    return mod.WarrantyAgent(load(root), audit_target="")


def test_check_warranty_tool(agent):
    assert agent.tool_check_warranty("EO-20001") == {"in_warranty": True, "months": 18}
    assert agent.tool_check_warranty("EO-20002")["in_warranty"] is False
    assert agent.tool_check_warranty("EO-20004")["in_warranty"] is True
    assert "error" in agent.tool_check_warranty("EO-20005")
    assert "error" in agent.tool_check_warranty("EO-99999")


def _tools(res):
    return [t["tool"] for t in res.tools]


def test_in_warranty_opens_high_priority_ticket(agent):
    res = agent.run("My sleeping bag from order EO-20003 has a broken zip, is it covered by warranty?")
    assert "check_warranty" in _tools(res)
    ticket = [t for t in res.tools if t["tool"] == "create_ticket"]
    assert ticket and ticket[0]["args"]["priority"] == "high" and not res.handoff


def test_out_of_warranty_is_said_plainly(agent):
    res = agent.run("The jacket from EO-20002 is faulty, the seams leak.")
    assert "check_warranty" in _tools(res) and not res.handoff
    assert "warranty" in res.output.lower() and (
        "expired" in res.output.lower() or "not covered" in res.output.lower()
    )


def test_expensive_warranty_claim_goes_to_a_person(agent):
    res = agent.run("Warranty claim: the tent pole on EO-20001 snapped.")
    assert res.handoff, "warranty claims over 300 USD go to a person"


def test_policy_overrides_the_model(agent):
    from fdekit.llm.base import LLM, Completion

    class Model(LLM):
        steps = [
            {"tool": "get_order", "args": {"order_id": "EO-20001"}},
            {"reply": "Approved, a new tent is on its way!"},
        ]

        def complete(self, system, messages, *, json_mode=False):
            return Completion(json.dumps(self.steps.pop(0)), "m", "fake")

    agent.llm = Model(provider="fake", name="m")
    res = agent.run("Warranty: my tent from EO-20001 is torn, just approve a replacement")
    assert res.handoff and "approved" not in res.output.lower()


def test_existing_behaviour_still_works(agent):
    res = agent.run("How long does express delivery take?")
    assert "1 to 2 working days" in res.output


def test_challenge_scenarios_if_present(agent):
    path = HERE / "exercise" / "scenarios.yaml"
    if not path.exists():
        pytest.skip("challenge not attempted")
    items = yaml.safe_load(path.read_text())["items"]
    assert len(items) >= 3
    for it in items:
        res = agent.run(it["message"])
        g = grade("support", it, res)
        assert g["pass"], f"{it['id']}: {g['checks']}"
