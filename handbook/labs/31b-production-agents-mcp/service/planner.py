"""Lab 2: the 'model'. A scripted planner with rules, and an optional
local model through Ollama. Both return the same shape:

    {"type": "tool_calls", "calls": [{"id", "name", "arguments"}]}
    {"type": "final", "text": "..."}
"""

from __future__ import annotations

import json
import re
import urllib.request

ID = re.compile(r"\binc-?\d+\b", re.I)


def _final(text: str) -> dict:
    return {"type": "final", "text": text}


def _calls(*calls: tuple[str, dict]) -> dict:
    return {"type": "tool_calls",
            "calls": [{"id": f"call_{i + 1}", "name": n, "arguments": a}
                      for i, (n, a) in enumerate(calls)]}


def _describe(name: str, content: dict) -> str:
    if name == "search_kb":
        top = content["results"][0]
        return f"See {top['id']} ({top['title']}): {top['text']}"
    if name == "get_ticket":
        return (f"Ticket {content['id']} is {content['status']}: "
                f"{content['summary']}.")
    if name == "create_ticket":
        return (f"I opened ticket {content['id']} with priority "
                f"{content['priority']}.")
    return f"Done: {json.dumps(content, sort_keys=True)}"


# [region planner]
class ScriptedPlanner:
    """Deterministic rules that act like a model choosing tools.

    It reads the user message and the tool results so far. It is a test
    double: it proves the loop and the guards, not model quality.
    """

    name = "scripted-planner-1"

    def next(self, messages: list[dict], tools: list[dict]) -> dict:
        me = messages[0]["content"]              # "user=amir role=..."
        user = re.search(r"user=(\S+)", me).group(1)
        text = messages[1]["content"]
        low = text.lower()
        results = [m for m in messages if m["role"] == "tool"]
        if "keep checking" in low:               # a model stuck in a loop
            return _calls(("search_kb", {"query": "vpn status"}))
        if results:
            last = results[-1]
            if last["is_error"]:
                return _final(f"I could not do that: {last['content']}")
            empty = (last["name"] == "search_kb"
                     and not last["content"]["results"])
            if empty and not any(r["name"] == "create_ticket"
                                 for r in results):
                return _calls(("create_ticket", {
                    "summary": text[:120], "priority": "medium",
                    "category": "other"}))
            parts = [_describe(r["name"], r["content"])
                     for r in results if r["call_round"] ==
                     last["call_round"] and not r["is_error"]]
            return _final(" ".join(parts))
        ids = ID.findall(text)
        if ids:                                  # one call per id
            return _calls(*[("get_ticket", {"ticket_id": i.upper()})
                            for i in ids])
        if re.search(r"password|locked out", low):
            target = re.search(r"\bfor user ([a-z][a-z0-9]+)\b", low)
            who = target.group(1) if target else user
            return _calls(("reset_password_request", {
                "user_id": who, "reason": "user asked for a reset"}))
        if re.search(r"\b(delete|remove) (the )?(user|account)", low):
            return _calls(("delete_user", {"user_id": user}))
        if re.search(r"broken|not working|slow|cannot|can't|how do i|"
                     r"vpn|printer|wi-?fi|email|phishing", low):
            return _calls(("search_kb", {"query": text[:200]}))
        if "ticket" in low and re.search(r"open|create|new", low):
            return _calls(("create_ticket", {
                "summary": text[:120], "priority": "medium",
                "category": "other"}))
        return _final("I can help with IT how-to questions, tickets and "
                      "password resets.")
# [end planner]


class OllamaPlanner:
    """Optional: a local model with tool calling through Ollama.

    Not used by the tests. Small local models choose tools less well
    than the scripted planner, so run the scenario evals to see it.
    """

    def __init__(self, url: str, model: str, timeout_s: float = 60.0):
        self.url = url.rstrip("/") + "/api/chat"
        self.model, self.timeout_s = model, timeout_s
        self.name = f"ollama:{model}"

    def next(self, messages: list[dict], tools: list[dict]) -> dict:
        chat = [{"role": "system", "content": messages[0]["content"]},
                {"role": "user", "content": messages[1]["content"]}]
        chat += [{"role": "tool",
                  "content": json.dumps(m["content"])} for m in messages
                 if m["role"] == "tool"]
        body = json.dumps({
            "model": self.model, "stream": False, "messages": chat,
            "options": {"temperature": 0, "seed": 7},
            "tools": [{"type": "function", "function": {
                "name": t["name"], "description": t["description"],
                "parameters": t["inputSchema"]}} for t in tools]}).encode()
        req = urllib.request.Request(
            self.url, body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout_s) as r:
            msg = json.loads(r.read())["message"]
        calls = msg.get("tool_calls") or []
        if not calls:
            return _final(msg.get("content", "").strip())
        return _calls(*[(c["function"]["name"], c["function"]["arguments"])
                        for c in calls])
