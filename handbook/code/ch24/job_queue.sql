-- [region table]
CREATE TABLE jobs (
  id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  tenant       text NOT NULL,
  request_key  text NOT NULL,        -- the client sends it
  input_hash   text NOT NULL,        -- same key, other input: 409
  input_ref    text NOT NULL,        -- link to object storage
  state        text NOT NULL DEFAULT 'waiting' CHECK (state IN
    ('waiting', 'running', 'delayed', 'done', 'dead', 'cancelled')),
  sort_at      timestamptz NOT NULL, -- created + 2 h x priority
  run_after    timestamptz,          -- only for delayed jobs
  attempts     int NOT NULL DEFAULT 0,
  max_attempts int NOT NULL DEFAULT 5,
  lease_until  timestamptz,
  result_ref   text,
  last_error   text,
  UNIQUE (tenant, request_key)       -- a second click finds this row
);
CREATE INDEX jobs_waiting ON jobs (sort_at, id) WHERE state = 'waiting';
CREATE INDEX jobs_delayed ON jobs (run_after) WHERE state = 'delayed';
CREATE INDEX jobs_running ON jobs (lease_until) WHERE state = 'running';
-- [end table]

-- [region add]
INSERT INTO jobs (tenant, request_key, input_hash, input_ref, sort_at)
VALUES (%(tenant)s, %(key)s, %(hash)s, %(input)s,
        now() + %(priority)s * interval '2 hours')
ON CONFLICT (tenant, request_key) DO NOTHING
RETURNING id;
-- [end add]

-- [region find]
SELECT id, input_hash = %(hash)s AS same_input
FROM jobs WHERE tenant = %(tenant)s AND request_key = %(key)s;
-- [end find]

-- [region claim]
UPDATE jobs SET state = 'running', attempts = attempts + 1,
                lease_until = now() + interval '60 seconds'
WHERE id = (SELECT id FROM jobs WHERE state = 'waiting'
            ORDER BY sort_at, id
            LIMIT 1 FOR UPDATE SKIP LOCKED)
RETURNING id, attempts, input_ref;
-- [end claim]

-- [region heartbeat]
UPDATE jobs SET lease_until = now() + interval '60 seconds'
WHERE id = %(id)s AND attempts = %(attempt)s AND state = 'running'
RETURNING id;
-- [end heartbeat]

-- [region finish]
UPDATE jobs SET state = 'done', result_ref = %(result)s,
                lease_until = NULL
WHERE id = %(id)s AND attempts = %(attempt)s AND state = 'running'
RETURNING id;               -- no row: you lost the job, throw it away
-- [end finish]

-- [region fail]
UPDATE jobs SET
  state = CASE WHEN %(permanent)s OR attempts >= max_attempts
               THEN 'dead' ELSE 'delayed' END,
  run_after = now() + %(wait_s)s * interval '1 second',
  last_error = %(error)s, lease_until = NULL
WHERE id = %(id)s AND attempts = %(attempt)s AND state = 'running'
RETURNING state;
-- [end fail]

-- [region rescue]
UPDATE jobs SET
  state = CASE WHEN attempts >= max_attempts
               THEN 'dead' ELSE 'delayed' END,
  run_after = now() + attempts * interval '30 seconds',
  last_error = 'worker went silent', lease_until = NULL
WHERE state = 'running' AND lease_until < now();
-- [end rescue]

-- [region wake]
UPDATE jobs SET state = 'waiting', run_after = NULL
WHERE state = 'delayed' AND run_after <= now();
-- [end wake]
