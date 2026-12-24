-- [region setup]
CREATE TABLE tickets (month text, status text);
INSERT INTO tickets VALUES
  ('2026-10', 'open'), ('2026-10', 'closed'), ('2026-10', 'closed'),
  ('2026-11', 'closed'), ('2026-11', 'waiting');
-- [end setup]

-- [region solution]
SELECT month,
       count(*) FILTER (WHERE status = 'open')   AS open,
       count(*) FILTER (WHERE status = 'closed') AS closed,
       count(*) FILTER (WHERE status NOT IN ('open', 'closed')
                           OR status IS NULL)    AS other,
       count(*)                                  AS total
FROM tickets
GROUP BY month
ORDER BY month;
-- [end solution]

-- [region portable]
SELECT month,
       sum(CASE WHEN status = 'open' THEN 1 ELSE 0 END)   AS open,
       sum(CASE WHEN status = 'closed' THEN 1 ELSE 0 END) AS closed,
       sum(CASE WHEN status IN ('open', 'closed')
                THEN 0 ELSE 1 END)                        AS other,
       count(*)                                           AS total
FROM tickets GROUP BY month ORDER BY month;
-- [end portable]
