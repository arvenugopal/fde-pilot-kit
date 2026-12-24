"""The shapes that the model must fill. Text values, checked later in code."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

# [region read]
FieldName = Literal[
    "event", "place", "first_day", "last_day", "visitors", "sound",
    "sound_end", "fire", "stewards", "first_aid_posts",
    "insurance_cover", "insurance_from", "insurance_until"]
DocType = Literal["application", "site_plan", "safety_plan", "insurance",
                  "noise_note", "other", "unreadable"]


class Shape(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Found(Shape):
    field: FieldName
    value: str      # plain form: 2027-06-19, 22:30, 900, yes
    quote: str      # the exact words in the document


class DocRead(Shape):
    doc_type: DocType
    found: list[Found]
    other_requests: list[str]   # wishes that fit no field
# [end read]


# [region draft]
Step = Literal["approve", "ask", "weigh"]


class Reason(Shape):
    rule_id: str    # for example S5
    quote: str      # exact words from that rule
    text: str       # one or two plain sentences for the officer


class Draft(Shape):
    step: Step
    reasons: list[Reason]
    questions: list[str]        # questions for the applicant
# [end draft]


def flat_schema(shape: type[BaseModel]) -> dict[str, Any]:
    """JSON Schema without $ref. Gemini's page does not list $ref."""
    schema = shape.model_json_schema()
    parts = schema.pop("$defs", {})

    def walk(node: Any) -> Any:
        if isinstance(node, list):
            return [walk(item) for item in node]
        if not isinstance(node, dict):
            return node
        if "$ref" in node:
            return walk(parts[node["$ref"].rsplit("/", 1)[1]])
        return {key: walk(value) for key, value in node.items()}

    return walk(schema)
