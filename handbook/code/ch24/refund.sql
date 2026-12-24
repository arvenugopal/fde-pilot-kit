-- [region tables]
CREATE TABLE order_line (
  id             text PRIMARY KEY,
  customer_id    text NOT NULL,
  paid_cents     int NOT NULL,
  refunded_cents int NOT NULL DEFAULT 0,
  CHECK (refunded_cents BETWEEN 0 AND paid_cents)  -- never too much
);
CREATE TABLE decision (
  id             uuid PRIMARY KEY,
  line_id        text NOT NULL REFERENCES order_line,
  result         text NOT NULL CHECK (result IN
                   ('allow', 'person', 'refuse')),
  amount_cents   int NOT NULL,
  rules_version  text NOT NULL,
  valid_until    timestamptz NOT NULL              -- one hour
);
CREATE TABLE refund (
  decision_id    uuid PRIMARY KEY REFERENCES decision,  -- never twice
  line_id        text NOT NULL REFERENCES order_line,
  amount_cents   int NOT NULL CHECK (amount_cents > 0),
  state          text NOT NULL DEFAULT 'created'
    CHECK (state IN ('created', 'sent', 'paid', 'unknown', 'failed'))
);
-- [end tables]

-- [region refund]
WITH new_refund AS (
  INSERT INTO refund (decision_id, line_id, amount_cents)
  SELECT d.id, d.line_id, d.amount_cents
  FROM decision d JOIN order_line l ON l.id = d.line_id
  WHERE d.id = %(decision)s
    AND l.customer_id = %(customer_from_login)s
    AND d.result = 'allow'
    AND d.rules_version = %(rules_today)s
    AND now() < d.valid_until
  ON CONFLICT (decision_id) DO NOTHING             -- never twice
  RETURNING line_id, amount_cents
)
UPDATE order_line o                 -- CHECK: never more than was paid
SET refunded_cents = refunded_cents + n.amount_cents
FROM new_refund n WHERE o.id = n.line_id
RETURNING o.refunded_cents;
-- [end refund]

-- [region give_back]
WITH failed AS (
  UPDATE refund SET state = 'failed'
  WHERE decision_id = %(decision)s
    AND state IN ('created', 'sent', 'unknown')
  RETURNING line_id, amount_cents
)
UPDATE order_line o
SET refunded_cents = refunded_cents - f.amount_cents
FROM failed f WHERE o.id = f.line_id
RETURNING o.refunded_cents;
-- [end give_back]
