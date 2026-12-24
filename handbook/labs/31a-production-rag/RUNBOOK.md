# Runbook: Kelapa RAG service

Kelapa Logistics is an invented company. This runbook belongs to the
production RAG track of the enhanced FDE handbook. Adapt names, numbers
and contacts to your own customer.

## What the service does

`POST /ask` takes a question and an API key. The key decides the user and
the groups. The service searches only chunks those groups may read, answers
with numbered citations, or refuses. Every answer writes one audit record.

| Endpoint | Who calls it | Meaning |
|---|---|---|
| `GET /healthz` | Kubernetes liveness probe | The process is alive |
| `GET /readyz` | Readiness and startup probe | The index is loaded (503 if not) |
| `GET /metrics` | Prometheus | Counters and histograms (no key, network policy only) |
| `POST /ask` | Clients with `X-API-Key` | Answer with citations or a refusal |
| `POST /admin/reindex` | Keys in group `admins` | Sync the corpus, swap the index |

## Signals to watch

| Metric or log | Normal | Alert when |
|---|---|---|
| `rag_request_seconds` p95 | under 0.5 s with the fake model | over 2 s for 10 minutes |
| `rag_requests_total{status="500"}` | 0 | any for 5 minutes |
| `rag_answers_total{outcome="low_support"}` share | about 10-20% | doubles in a day |
| `rag_answers_total{outcome="citation_check_failed"}` | near 0 | over 2% |
| `rag_injection_blocked_total{where="passage"}` | rare | any new document triggers it |
| `rag_rate_limited_total` | rare | one key keeps hitting it |
| Log event `reindex` with `failed` not empty | empty | any file fails |

## Playbook 1: recall dropped (more refusals, or the gate fails)

1. Run the gate on the live corpus:
   `python3 handbook/labs/31a-production-rag/evalgate.py --verbose`.
   Note which items fail and their reason.
2. Reason `low_support` on questions that used to pass: the search does
   not find the passage. Check the last `reindex` log line. Was a document
   changed, renamed or moved to another ACL group?
3. Look at `failed` in the reindex report. A file without front matter or
   without an `acl` list is skipped on purpose. Fix the file, reindex.
4. Check that the question words still appear in the document. A policy
   rewrite can change "annual leave" to "vacation". Keyword search and the
   stand-in embedder only know spelling. Add the old word or a synonym line.
5. If you changed chunk size, overlap, `RAG_TOP_K` or `RAG_MIN_SUPPORT`,
   roll back and compare on the golden set first.
6. Add every new real failure to `data/golden.yaml`. Never lower a gate
   number to make a release pass.

## Playbook 2: latency rose

1. Check `rag_request_seconds` and the `latency_ms` field in the `http`
   log lines. Is it all requests or one path?
2. If `RAG_MODEL=ollama`: the model is the usual cause. Check the model
   host, its queue and `RAG_MODEL_TIMEOUT_S`. Retries add time: three tries
   with backoff can triple the worst case.
3. Check the cache: `rag_cache_total{result="hit"}`. A reindex changes the
   index version, so the hit rate drops to zero for a while. That is
   expected.
4. Check CPU throttling and memory against the limits in
   `k8s/deployment.yaml`. The index lives in memory in every pod.
5. Scale out (more replicas) only after you know the cause. The rate limit
   is per pod, so more pods also means a higher total limit.

## Playbook 3: a document must be removed now

Examples: a wrong policy went live, or personal data was published.

1. Delete or fix the file in the corpus source (Git, bucket or share).
2. Call `POST /admin/reindex` with an admin key on every pod, or restart
   the deployment: `kubectl rollout restart deployment/kelapa-rag`.
3. Check the response: the document id must be in `removed`.
4. The cache key includes the index version, so old cached answers are not
   served again. Restarting the pods also clears the cache.
5. Search the audit log for the chunk ids of that document (field `cited`)
   to find who received an answer from it. Tell the data owner.
6. The audit log stores a masked question and a hash. If the document
   held personal data, check your retention rule for the audit log too.

## Playbook 4: a key leaked or one client misbehaves

1. Remove the key from the `RAG_API_KEYS` secret and restart the pods.
2. Find its requests in the audit log by `user`.
3. Issue a new key (at least 16 random characters, better 32).

## Release checklist

- [ ] `LAB=solution python3 -m pytest handbook/labs/31a-production-rag` passes
- [ ] `evalgate.py` passes (exit code 0) on the release corpus
- [ ] Image builds, runs as user 10001, `HEALTHCHECK` is healthy
- [ ] New secrets in the secret store, not in Git
- [ ] Dashboard and the alerts above exist before the first user
