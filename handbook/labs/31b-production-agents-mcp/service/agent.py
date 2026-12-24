"""Lab 2 to 4: the agent loop with budgets, guards and reliable tools."""

from __future__ import annotations

import hashlib
import json
import random
import time
from dataclasses import dataclass, field

from .audit import AuditTrail
from .policy import (ApprovalError, ApprovalStore, authorize, canonical,
                     idempotency_key)
from .reliability import (CircuitBreaker, CircuitOpen, ToolTimeout,
                          call_with_policy)
from .tools import REGISTRY, Context, ToolProblem, TransientError, validate


@dataclass
class Limits:
    max_steps: int = 6
    max_tool_calls: int = 8
    max_tokens: int = 6000
    max_seconds: float = 30.0
    same_call_limit: int = 2


@dataclass
class RunResult:
    status: str            # done, waiting_approval, step_limit, ...
    answer: str
    steps: int
    tool_calls: int
    tokens: int
    trace: list[dict] = field(default_factory=list)
    approval_id: str = ""


def estimate_tokens(obj) -> int:
    """About 4 characters per token. Good enough for a budget."""
    return len(json.dumps(obj, default=str)) // 4 + 1


def short_hash(args: dict) -> str:
    return hashlib.sha256(canonical(args).encode()).hexdigest()[:12]


class Agent:
    def __init__(self, planner, backend, approvals: ApprovalStore,
                 audit: AuditTrail, limits: Limits, tool_timeout_s=2.0,
                 tool_retries=2, breaker_threshold=3, breaker_reset_s=30.0,
                 seed=7, clock=time.monotonic, sleep=time.sleep,
                 metrics=None) -> None:
        self.planner, self.backend = planner, backend
        self.approvals, self.audit, self.limits = approvals, audit, limits
        self.tool_timeout_s, self.tool_retries = tool_timeout_s, tool_retries
        self.breakers = {name: CircuitBreaker(breaker_threshold,
                                              breaker_reset_s, clock)
                         for name in REGISTRY}
        self.rng = random.Random(seed)
        self.clock, self.sleep, self.metrics = clock, sleep, metrics
        self.tools = [REGISTRY[n].as_mcp() for n in sorted(REGISTRY)]

    def _count(self, name: str, **labels) -> None:
        if self.metrics is not None:
            self.metrics[name].inc(**labels)

    # [region execute]
    def execute(self, name: str, args, ctx: Context) -> dict:
        """Run one tool call through every guard. Always returns a result
        the model can read: {"is_error", "content"} (+ "pending")."""
        spec = REGISTRY.get(name)
        if spec is None:
            self._count("unknown_tool")
            return {"is_error": True, "content":
                    f"unknown tool '{name}'. Tools: {sorted(REGISTRY)}"}
        problems = validate(spec.schema, args)
        if problems:
            return {"is_error": True,
                    "content": "invalid arguments: " + "; ".join(problems)}
        decision = authorize(ctx.role, name, spec.risky, args, ctx.user)
        self.audit.write(event="tool_decision", tool=name, user=ctx.user,
                         role=ctx.role, decision=decision,
                         args_hash=short_hash(args),
                         conversation=ctx.conversation_id,
                         request_id=ctx.request_id)
        if decision == "deny":
            self._count("blocked", tool=name)
            return {"is_error": True, "content":
                    f"permission denied: role {ctx.role} may not use "
                    f"{name} with these arguments"}
        if decision == "approve":
            item = self.approvals.request(name, args, ctx.user, ctx.role,
                                          ctx.conversation_id)
            return {"is_error": False, "pending": True, "content": {
                "approval_id": item.id, "status": item.status}}
        return self.run_tool(name, args, ctx)
    # [end execute]

    def run_tool(self, name: str, args: dict, ctx: Context,
                 approval_id: str = "") -> dict:
        spec = REGISTRY[name]
        handler = getattr(self.backend, name)
        if spec.writes:
            key = idempotency_key(ctx.conversation_id, name, args)
            def fn():
                return handler(args, ctx, key)
        else:
            def fn():
                return handler(args, ctx)
        # A write with an idempotency key is safe to retry.
        try:
            result, attempts = call_with_policy(
                fn, self.tool_timeout_s, self.tool_retries,
                self.breakers[name], idempotent=spec.idempotent,
                rng=self.rng, sleep=self.sleep)
        except ToolProblem as err:
            outcome, out = "problem", {"is_error": True,
                                       "content": str(err)}
            attempts = 1
        except CircuitOpen:
            outcome, attempts = "circuit_open", 0
            out = {"is_error": True, "content": f"{name} is paused "
                   "after repeated failures. Try again later."}
        except ToolTimeout:
            outcome, attempts = "timeout", self.tool_retries + 1
            out = {"is_error": True, "content": f"{name} did not answer "
                   "in time. A write may or may not have happened."}
        except TransientError:
            outcome, attempts = "failed", self.tool_retries + 1
            out = {"is_error": True, "content": f"{name} failed with a "
                   "temporary error. Try again later."}
        except Exception:                       # noqa: BLE001
            outcome, attempts = "crashed", 1
            out = {"is_error": True,
                   "content": f"{name} failed with an internal error."}
        else:
            outcome, out = "ok", {"is_error": False, "content": result}
        self._count("tool_calls", tool=name, outcome=outcome)
        self.audit.write(event="tool_call", tool=name, user=ctx.user,
                         role=ctx.role, outcome=outcome,
                         attempts=attempts, args_hash=short_hash(args),
                         approved=bool(approval_id), approval_id=approval_id,
                         conversation=ctx.conversation_id,
                         request_id=ctx.request_id)
        return out

    # [region loop]
    def run(self, message: str, ctx: Context) -> RunResult:
        lim, start = self.limits, self.clock()
        messages = [{"role": "system",
                     "content": f"user={ctx.user} role={ctx.role}"},
                    {"role": "user", "content": message}]
        trace: list[dict] = []
        seen: dict[str, int] = {}
        calls = tokens = 0
        for step in range(1, lim.max_steps + 1):
            tokens += estimate_tokens(messages) + estimate_tokens(self.tools)
            if tokens > lim.max_tokens:
                return self._end("token_budget", step - 1, calls, tokens,
                                 trace)
            if self.clock() - start > lim.max_seconds:
                return self._end("time_limit", step - 1, calls, tokens,
                                 trace)
            t0 = self.clock()
            decision = self.planner.next(messages, self.tools)
            trace.append({"step": step, "kind": "model",
                          "decision": decision["type"],
                          "ms": round((self.clock() - t0) * 1000, 1)})
            if decision["type"] == "final":
                return self._end("done", step, calls, tokens, trace,
                                 decision["text"])
            for call in decision["calls"]:
                calls += 1
                if calls > lim.max_tool_calls:
                    return self._end("tool_limit", step, calls - 1,
                                     tokens, trace)
                sig = call["name"] + canonical(call["arguments"])
                seen[sig] = seen.get(sig, 0) + 1
                if seen[sig] > lim.same_call_limit:
                    return self._end("stuck", step, calls - 1, tokens,
                                     trace)
                t0 = self.clock()
                out = self.execute(call["name"], call["arguments"], ctx)
                trace.append({
                    "step": step, "kind": "tool", "tool": call["name"],
                    "args_hash": short_hash(call["arguments"])
                    if isinstance(call["arguments"], dict) else "-",
                    "error": out["is_error"],
                    "pending": bool(out.get("pending")),
                    "ms": round((self.clock() - t0) * 1000, 1)})
                messages.append({"role": "tool", "id": call["id"],
                                 "name": call["name"], "call_round": step,
                                 **out})
                if out.get("pending"):
                    # Stop here. A person decides, the run does not wait.
                    approval = out["content"]["approval_id"]
                    return self._end(
                        "waiting_approval", step, calls, tokens, trace,
                        "A helpdesk lead must approve this first. "
                        f"Approval id: {approval}.", approval)
        return self._end("step_limit", lim.max_steps, calls, tokens, trace)
    # [end loop]

    def _end(self, status, steps, calls, tokens, trace, answer="",
             approval_id="") -> RunResult:
        if not answer:
            answer = ("I stopped before finishing. A person from the "
                      f"helpdesk will look at it (reason: {status}).")
        self._count("runs", status=status)
        return RunResult(status, answer, steps, calls, tokens, trace,
                         approval_id)

    # [region approve]
    def decide(self, approval_id: str, approver: Context, approve: bool,
               reason: str = "") -> dict:
        """A person approves or rejects. On yes, run the exact call once."""
        item = self.approvals.decide(approval_id, approver.user,
                                     approver.role, approve, reason)
        self.audit.write(event="approval", approval_id=item.id,
                         tool=item.tool, requested_by=item.requested_by,
                         decided_by=approver.user, status=item.status,
                         args_hash=item.args_hash[:12])
        if item.status != "approved":
            return {"approval_id": item.id, "status": item.status}
        self.approvals.check_unchanged(item)
        ctx = Context(item.requested_by, item.role, item.conversation_id,
                      approver.request_id)
        out = self.run_tool(item.tool, item.args, ctx, item.id)
        item.status = "executed" if not out["is_error"] else "failed"
        return {"approval_id": item.id, "status": item.status,
                "result": out["content"]}
    # [end approve]


__all__ = ["Agent", "ApprovalError", "Limits", "RunResult"]
