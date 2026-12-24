"""Lab 1: tool schemas, argument checks, the registry and the backend."""

from __future__ import annotations

import re
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import yaml


class ToolProblem(Exception):
    """An error the model may read and fix, such as a bad ticket id."""


class TransientError(Exception):
    """A temporary backend error. Safe to retry if the tool is idempotent."""


# [region schemas]
TICKET_ID = {"type": "string", "pattern": r"^INC-\d{5}$",
             "description": "Ticket id such as INC-10001"}
USER_ID = {"type": "string", "pattern": r"^[a-z][a-z0-9]{1,19}$",
           "description": "Login name such as amir"}

SCHEMAS = {
    "search_kb": {
        "type": "object", "additionalProperties": False,
        "required": ["query"],
        "properties": {"query": {"type": "string", "minLength": 2,
                                 "maxLength": 200}}},
    "get_ticket": {
        "type": "object", "additionalProperties": False,
        "required": ["ticket_id"], "properties": {"ticket_id": TICKET_ID}},
    "create_ticket": {
        "type": "object", "additionalProperties": False,
        "required": ["summary", "priority", "category"],
        "properties": {
            "summary": {"type": "string", "minLength": 5,
                        "maxLength": 200},
            "priority": {"type": "string",
                         "enum": ["low", "medium", "high"]},
            "category": {"type": "string",
                         "enum": ["network", "hardware", "software",
                                  "access", "other"]}}},
    "reset_password_request": {
        "type": "object", "additionalProperties": False,
        "required": ["user_id", "reason"],
        "properties": {"user_id": USER_ID,
                       "reason": {"type": "string", "minLength": 5,
                                  "maxLength": 200}}},
}
# [end schemas]


# [region validate]
TYPES = {"string": str, "integer": int, "boolean": bool, "object": dict}


def validate(schema: dict, args) -> list[str]:
    """Check flat JSON Schema keywords. Return readable problems."""
    if not isinstance(args, dict):
        return ["arguments must be a JSON object"]
    props = schema.get("properties", {})
    errors = [f"missing required field '{name}'"
              for name in schema.get("required", []) if name not in args]
    if schema.get("additionalProperties") is False:
        errors += [f"unknown field '{name}'" for name in args
                   if name not in props]
    for name, value in args.items():
        rule = props.get(name)
        if rule is None:
            continue
        kind = TYPES[rule["type"]]
        if not isinstance(value, kind) or (kind is int and
                                           isinstance(value, bool)):
            errors.append(f"'{name}' must be a {rule['type']}")
            continue
        if "enum" in rule and value not in rule["enum"]:
            errors.append(f"'{name}' must be one of {rule['enum']}")
        if kind is str:
            if len(value) < rule.get("minLength", 0):
                errors.append(f"'{name}' is too short")
            if len(value) > rule.get("maxLength", 10**9):
                errors.append(f"'{name}' is too long")
            if "pattern" in rule and not re.fullmatch(rule["pattern"],
                                                      value):
                errors.append(f"'{name}' has the wrong format: "
                              f"{rule.get('description', rule['pattern'])}")
    return errors
# [end validate]


@dataclass(frozen=True)
class ToolSpec:
    name: str
    title: str
    description: str
    schema: dict
    writes: bool = False        # changes data
    risky: bool = False         # needs a human approval first
    idempotent: bool = True     # safe to retry with the same arguments

    def as_mcp(self) -> dict:
        return {"name": self.name, "title": self.title,
                "description": self.description,
                "inputSchema": self.schema}


# [region registry]
REGISTRY: dict[str, ToolSpec] = {t.name: t for t in [
    ToolSpec("search_kb", "Search the IT knowledge base",
             "Find help articles. Use it first for how-to questions. "
             "Returns up to 3 articles with id, title and text.",
             SCHEMAS["search_kb"]),
    ToolSpec("get_ticket", "Read one ticket",
             "Read the status of a ticket by its id, such as INC-10001. "
             "Employees can read only their own tickets.",
             SCHEMAS["get_ticket"]),
    ToolSpec("create_ticket", "Open a new ticket",
             "Open a helpdesk ticket when no article solves the problem. "
             "Repeating the same call returns the same ticket.",
             SCHEMAS["create_ticket"], writes=True),
    ToolSpec("reset_password_request", "Request a password reset",
             "Ask for a password reset link for a user. A person on the "
             "helpdesk must approve it before anything happens.",
             SCHEMAS["reset_password_request"], writes=True, risky=True),
]}
# [end registry]


STOP = set("""the and for with your you this that from are was not
how can does what when where who why please my our its has have get
new open use using still after then them they one all any out
ticket tickets create""".split())


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower())
            if len(w) > 2 and w not in STOP}


@dataclass
class Context:
    user: str
    role: str
    conversation_id: str = "-"
    request_id: str = "-"


@dataclass
class Backend:
    """The helpdesk system behind the tools (in memory for the lab)."""

    kb: list[dict]
    tickets: dict[str, dict]
    resets: list[dict] = field(default_factory=list)
    by_key: dict[str, str] = field(default_factory=dict)
    next_id: int = 10005
    lock: threading.Lock = field(default_factory=threading.Lock)

    @classmethod
    def load(cls, data_dir: Path) -> Backend:
        kb = yaml.safe_load((data_dir / "kb.yaml").read_text("utf-8"))
        rows = yaml.safe_load((data_dir / "tickets.yaml").read_text("utf-8"))
        return cls(kb=kb, tickets={t["id"]: t for t in rows})

    def search_kb(self, args: dict, ctx: Context) -> dict:
        q = words(args["query"])
        scored = sorted(((len(q & words(a["title"] + " " + a["text"])),
                          a["id"]) for a in self.kb), key=lambda p:
                        (-p[0], p[1]))
        best = [i for score, i in scored if score >= 1][:3]
        found = [a for i in best for a in self.kb if a["id"] == i]
        return {"results": [{"id": a["id"], "title": a["title"],
                             "text": a["text"]} for a in found]}

    def get_ticket(self, args: dict, ctx: Context) -> dict:
        ticket = self.tickets.get(args["ticket_id"])
        # Same answer for "missing" and "not yours": no existence leak.
        if ticket is None or (ctx.role == "employee"
                              and ticket["requester"] != ctx.user):
            raise ToolProblem(f"ticket {args['ticket_id']} not found")
        return dict(ticket)

    def create_ticket(self, args: dict, ctx: Context, key: str) -> dict:
        with self.lock:
            if key in self.by_key:              # a repeat: same ticket
                return {**self.tickets[self.by_key[key]], "repeat": True}
            ticket_id = f"INC-{self.next_id}"
            self.next_id += 1
            self.tickets[ticket_id] = {
                "id": ticket_id, "requester": ctx.user, "status": "new",
                "priority": args["priority"],
                "category": args["category"], "summary": args["summary"]}
            self.by_key[key] = ticket_id
            return {**self.tickets[ticket_id], "repeat": False}

    def reset_password_request(self, args: dict, ctx: Context,
                               key: str) -> dict:
        with self.lock:
            for r in self.resets:
                if r["key"] == key:
                    return {**r, "repeat": True}
            record = {"reset_id": f"RST-{len(self.resets) + 1:04d}",
                      "user_id": args["user_id"], "key": key,
                      "status": "link sent to the registered phone"}
            self.resets.append(record)
            return {**record, "repeat": False}


class FaultyBackend:
    """Wraps a backend and injects faults per tool, for Lab 4 and tests.

    faults = {"get_ticket": ["slow", "error", "ok"]} makes the first call
    slow, the second fail with a TransientError, the rest work.
    """

    def __init__(self, inner: Backend, faults: dict[str, list[str]],
                 slow_s: float = 0.3) -> None:
        self.inner, self.faults, self.slow_s = inner, faults, slow_s

    def __getattr__(self, name: str) -> Callable:
        real = getattr(self.inner, name)
        if name not in REGISTRY:
            return real

        def wrapped(*args, **kwargs):
            plan = self.faults.get(name, [])
            fault = plan.pop(0) if plan else "ok"
            if fault == "slow":
                time.sleep(self.slow_s)
            elif fault == "error":
                raise TransientError(f"{name}: backend returned 503")
            return real(*args, **kwargs)
        return wrapped
