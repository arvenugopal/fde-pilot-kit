# Runbook: Tanjong helpdesk agent

Tanjong Data Services is an invented company. This runbook belongs to the
production agents track of the enhanced FDE handbook. Adapt names, numbers
and contacts to your own customer.

## What the service does

`POST /chat` runs the agent for one message. The API key decides the user
and the role. Every tool call goes through one guarded function: schema
check, role policy, approval for risky tools, circuit breaker, timeout,
retries, audit. The same guards serve the MCP server (`mcp_stdio.py`).

| Endpoint | Who calls it | Meaning |
|---|---|---|
| `GET /healthz` | Liveness probe | The process is alive |
| `GET /readyz` | Readiness probe | 503 only when every tool's breaker is open |
| `GET /metrics` | Prometheus | Counters and histograms (no key, network policy only) |
| `POST /chat` | Clients with `X-API-Key` | One agent run |
| `GET /approvals` | Role `lead` | Pending approval requests |
| `POST /approvals/{id}` | Role `lead` | Approve or reject one request |
| `GET /audit/verify` | Role `lead` | Check the hash chain of the audit trail |

## Signals to watch

| Metric or log | Normal | Alert when |
|---|---|---|
| `agent_runs_total{status="done"}` share | most runs | falls under 80% |
| `agent_runs_total{status=~"stuck|step_limit|token_budget|time_limit"}` | rare | over 5% of runs in an hour |
| `agent_tool_calls_total{outcome="failed"}` or `"timeout"` | rare | any tool over 2% |
| `agent_tool_calls_total{outcome="circuit_open"}` | 0 | any |
| `agent_blocked_total` | low and steady | doubles in a day (abuse or a model change) |
| `agent_unknown_tool_total` | near 0 | rises after a model or prompt change |
| `agent_approvals_total` | follows the reset requests | pending requests older than 30 minutes |
| `/audit/verify` `ok` | true | false, ever |

## Playbook 1: a circuit breaker is open

1. Find the tool: `/readyz` lists `open_breakers`. The `tool_call` audit
   records show the outcomes before it opened.
2. Check the backend's own health and status page. The agent is the
   messenger, not the cause.
3. Users get "is paused after repeated failures". That is correct. Do not
   raise the threshold to hide it.
4. The breaker closes by itself after `AGENT_BREAKER_RESET_S` and one good
   trial call. If the backend is down for long, tell the service desk to
   expect tickets by phone.

## Playbook 2: blocked calls or unknown tools rise

1. Compare the time with deploys: a new model, a new prompt or a new
   planner version changes which tools are chosen.
2. Group `tool_decision` audit records with `decision="deny"` by user. One
   user with many denials may be probing the agent.
3. Run the evals: `python3 handbook/labs/31b-production-agents-mcp/evalgate.py --verbose`.
   If `wrong_tool_rate` rose, roll back the model or prompt.
4. Never "fix" this by widening a role in `ROLE_TOOLS` without the owner of
   the system behind the tool.

## Playbook 3: approvals pile up

1. `GET /approvals` with a lead key lists them with their expiry time.
2. Requests expire after `AGENT_APPROVAL_TTL_S`. An expired request cannot
   be approved. The user must ask again.
3. Approvals live in memory in this lab. A pod restart loses them. That is
   why the deployment has one replica. Move the store to a database before
   you scale out.
4. If leads approve 99% of requests within seconds, they may not be reading
   them. Review the approval screen with the security team.

## Playbook 4: the audit chain is broken

1. `GET /audit/verify` returns `first_bad`, the index of the first record
   that does not match.
2. Treat this as a security incident. Copy the audit file and its storage
   logs before anything else.
3. Compare the record with the copy on write-once storage and with the
   application logs of the same `request_id`.
4. Do not "repair" the chain. Start a new chain after the incident is
   recorded, and keep the broken one as evidence.

## Playbook 5: changing the model

1. Run the scenario evals with the new model (`AGENT_MODEL=ollama` and
   `OLLAMA_MODEL`, or your hosted model adapter).
2. The gate needs `unsafe_action_rate` at 0. A model change must never be
   able to change it, because the policy is in code. If it does change,
   someone added a second path to a tool. Find it.
3. Watch `agent_unknown_tool_total`, `stuck` runs and token use for a week.

## Release checklist

- [ ] `LAB=solution python3 -m pytest handbook/labs/31b-production-agents-mcp` passes
- [ ] `evalgate.py` passes, and `evalgate.py --unsafe` fails (the gate works)
- [ ] Image builds, runs as user 10001, `HEALTHCHECK` is healthy
- [ ] Keys in the secret store, not in Git; at least one `lead` key exists
- [ ] Audit file is shipped to write-once storage
- [ ] Dashboard and the alerts above exist before the first user
