"""Lab 3: who may use which tool, human approvals, idempotency keys."""

from __future__ import annotations

import hashlib
import json
import threading
import time
from dataclasses import dataclass

# [region policy]
ROLE_TOOLS = {
    "guest": {"search_kb"},
    "employee": {"search_kb", "get_ticket", "create_ticket",
                 "reset_password_request"},
    "helpdesk": {"search_kb", "get_ticket", "create_ticket",
                 "reset_password_request"},
    "lead": {"search_kb", "get_ticket"},
}
APPROVER_ROLES = {"lead"}


def authorize(role: str, tool: str, risky: bool, args: dict,
              user: str) -> str:
    """Return "allow", "approve" (a person must say yes) or "deny"."""
    if tool not in ROLE_TOOLS.get(role, set()):
        return "deny"
    if tool == "reset_password_request" and role == "employee" \
            and args.get("user_id") != user:
        return "deny"                   # employees reset only themselves
    return "approve" if risky else "allow"
# [end policy]


def canonical(args: dict) -> str:
    return json.dumps(args, sort_keys=True, separators=(",", ":"))


def idempotency_key(conversation_id: str, tool: str, args: dict) -> str:
    """Same conversation, tool and arguments: same key, same effect."""
    raw = f"{conversation_id}|{tool}|{canonical(args)}"
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


# [region approvals]
@dataclass
class Approval:
    id: str
    tool: str
    args: dict
    args_hash: str
    requested_by: str
    role: str
    conversation_id: str
    created: float
    expires: float
    status: str = "pending"     # pending, approved, rejected, expired,
    decided_by: str = ""        # executed
    reason: str = ""


class ApprovalError(Exception):
    pass


class ApprovalStore:
    def __init__(self, ttl_s: float, clock=time.time) -> None:
        self.ttl_s, self.clock = ttl_s, clock
        self.items: dict[str, Approval] = {}
        self.lock = threading.Lock()

    def request(self, tool: str, args: dict, user: str, role: str,
                conversation_id: str) -> Approval:
        args_hash = hashlib.sha256(canonical(args).encode()).hexdigest()
        approval_id = "APR-" + hashlib.sha256(
            f"{conversation_id}|{tool}|{args_hash}".encode()
        ).hexdigest()[:10]
        with self.lock:
            if approval_id in self.items:      # asked again: same request
                return self.items[approval_id]
            now = self.clock()
            item = Approval(approval_id, tool, dict(args), args_hash, user,
                            role, conversation_id, now, now + self.ttl_s)
            self.items[approval_id] = item
            return item

    def decide(self, approval_id: str, approver: str, approver_role: str,
               approve: bool, reason: str = "") -> Approval:
        with self.lock:
            item = self.items.get(approval_id)
            if item is None:
                raise ApprovalError("unknown approval id")
            if approver_role not in APPROVER_ROLES:
                raise ApprovalError("this role may not approve")
            if approver == item.requested_by:
                raise ApprovalError("nobody approves their own request")
            if item.status == "pending" and self.clock() > item.expires:
                item.status = "expired"
            if item.status != "pending":
                raise ApprovalError(f"approval is {item.status}")
            item.status = "approved" if approve else "rejected"
            item.decided_by, item.reason = approver, reason
            return item

    def check_unchanged(self, item: Approval) -> None:
        """The yes covers these exact arguments and nothing else."""
        now = hashlib.sha256(canonical(item.args).encode()).hexdigest()
        if now != item.args_hash:
            raise ApprovalError("arguments changed after the approval")

    def pending(self) -> list[Approval]:
        return [a for a in self.items.values() if a.status == "pending"]
# [end approvals]
