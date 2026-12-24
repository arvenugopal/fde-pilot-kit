"""One door between the model and the company systems (Chapter 13)."""
from __future__ import annotations

import copy
import re
import secrets
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from audit_log import AuditLog, digest

Args = dict[str, Any]


class BadArgs(ValueError):
    """The arguments break a rule."""


# [region tool]
@dataclass(frozen=True)
class Tool:
    name: str
    run: Callable[[str, Args], Any]   # gets the user id, then the args
    check: Callable[[Args], Args]     # returns clean args or raises
    right: str                        # right that the user must have
    needs_approval: bool = False
    reads_private: bool = False       # returns private data
    reads_untrusted: bool = False     # returns text from outsiders
    sends_out: bool = False           # can move data out of the company
# [end tool]


@dataclass(frozen=True)
class Caller:                         # comes from login, not the model
    user_id: str
    rights: frozenset[str]


# [region run]
@dataclass
class Run:                            # one conversation or one job
    caller: Caller
    saw_untrusted: bool = True        # False only for trusted input
    saw_private: bool = False
    calls: int = 0
# [end run]


@dataclass(frozen=True)
class Result:
    status: str                       # ok, denied, pending or failed
    value: Any = None
    reason: str = ""


# [region approvals]
@dataclass(frozen=True)
class Request:                        # the approver sees all of this
    user_id: str
    tool: str
    args: Args
    asked_at: float


@dataclass
class Approvals:
    """A yes is for one user, one tool, exact arguments, one time."""
    approvers: frozenset[str]         # people who may say yes
    max_age: float = 900.0            # seconds
    clock: Callable[[], float] = time.monotonic
    open: dict[str, Request] = field(default_factory=dict)
    _yes: dict[str, str] = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def _drop_old(self) -> None:
        limit = self.clock() - self.max_age
        self.open = {t: r for t, r in self.open.items()
                     if r.asked_at >= limit}
        self._yes = {t: p for t, p in self._yes.items()
                     if t in self.open}

    def ask(self, user_id: str, tool: str, args: Args) -> str:
        ticket = secrets.token_urlsafe(16)
        with self._lock:
            self._drop_old()
            self.open[ticket] = Request(
                user_id, tool, copy.deepcopy(args), self.clock())
        return ticket

    def approve(self, ticket: str, person: str) -> None:
        """Called by the approver's screen, never by the model."""
        with self._lock:
            self._drop_old()
            if ticket not in self.open:
                raise KeyError("unknown or old ticket")
            if person == self.open[ticket].user_id:
                raise PermissionError("nobody approves their own request")
            if person not in self.approvers:
                raise PermissionError("this person may not approve")
            self._yes[ticket] = person

    def use(self, ticket: str, user_id: str, tool: str,
            args: Args) -> str | None:
        """Return who said yes, or None. A ticket works only once."""
        with self._lock:
            self._drop_old()
            if ticket not in self._yes:
                return None
            asked = self.open[ticket]
            if digest([asked.user_id, asked.tool, asked.args]) != digest(
                    [user_id, tool, args]):
                return None
            del self.open[ticket]
            return self._yes.pop(ticket)
# [end approvals]


# [region gateway]
class Gateway:
    def __init__(self, tools: list[Tool], approvals: Approvals,
                 log: AuditLog, max_calls: int = 20) -> None:
        self.tools = {t.name: t for t in tools}     # the allow list
        self.approvals = approvals
        self.log = log
        self.max_calls = max_calls
        self._lock = threading.Lock()

    def call(self, run: Run, name: str, args: Args,
             ticket: str | None = None) -> Result:
        try:
            result = self._decide_and_run(run, name, args, ticket)
        except BadArgs as error:
            result = Result("denied", reason=str(error))
        except Exception as error:    # log the type, not the details
            result = Result("failed", reason=type(error).__name__)
        self.log.add(user=run.caller.user_id, tool=str(name),
                     args_digest=digest(args), status=result.status,
                     reason=result.reason)
        return result

    def _decide_and_run(self, run: Run, name: str, args: Args,
                        ticket: str | None) -> Result:
        with self._lock:              # parallel calls count correctly
            run.calls += 1
            number = run.calls
        if number > self.max_calls:
            return Result("denied", reason="too many calls in this run")
        tool = self.tools.get(name)
        if tool is None:
            return Result("denied", reason="tool is not on the list")
        user_id = run.caller.user_id
        if tool.right not in run.caller.rights:
            return Result("denied", reason="user lacks the right")
        clean = tool.check(args)
        risky_mix = (tool.sends_out and run.saw_private
                     and run.saw_untrusted)
        note = ""
        if tool.needs_approval or risky_mix:
            if ticket is None:
                new = self.approvals.ask(user_id, name, clean)
                return Result("pending", new, "a person must approve")
            person = self.approvals.use(ticket, user_id, name, clean)
            if person is None:
                return Result("denied", reason="approval is not valid")
            note = f"approved by {person}"
        run.saw_private |= tool.reads_private
        run.saw_untrusted |= tool.reads_untrusted
        return Result("ok", tool.run(user_id, clean), note)
# [end gateway]


def only_keys(args: Args, keys: set[str]) -> None:
    if not isinstance(args, dict) or set(args) != keys:
        raise BadArgs(f"expected exactly {sorted(keys)}")


# [region credit]
def check_credit(args: Args) -> Args:
    only_keys(args, {"order_id", "cents"})
    order_id, cents = args["order_id"], args["cents"]
    if not isinstance(order_id, str) or not re.fullmatch(
            r"[0-9]{1,12}", order_id):
        raise BadArgs("order_id must be 1 to 12 digits")
    if type(cents) is not int or not 1 <= cents <= 5_000:
        raise BadArgs("cents must be a whole number from 1 to 5000")
    return {"order_id": order_id, "cents": cents}
# [end credit]


ADDRESS = re.compile(r"[A-Za-z0-9._%+-]{1,64}"
                     r"@(?:[A-Za-z0-9-]{1,63}\.)+[A-Za-z]{2,63}")


def check_mail(args: Args) -> Args:
    """Checks the form only. It does not say who may get mail."""
    only_keys(args, {"to", "text"})
    to, text = args["to"], args["text"]
    if not isinstance(to, str) or not isinstance(text, str):
        raise BadArgs("to and text must be strings")
    if len(to) > 254 or not ADDRESS.fullmatch(to):
        raise BadArgs("to must be one plain address")
    if len(text) > 5_000:
        raise BadArgs("text is too long")
    return {"to": to.lower(), "text": text}
