-- [region setup]
CREATE TABLE clicks (user_id int, clicked_at timestamptz);
INSERT INTO clicks VALUES
  (1, '2026-12-01 23:50+00'), (1, '2026-12-02 00:05+00'),
  (1, '2026-12-02 00:35+00'),                 -- exactly 30 minutes
  (1, '2026-12-02 01:06+00'),                 -- 31 minutes
  (2, '2026-12-02 00:06+00'), (2, '2026-12-02 00:06+00');
-- [end setup]

-- [region solution]
WITH flagged AS (
  SELECT user_id, clicked_at,
         CASE WHEN clicked_at - lag(clicked_at) OVER (
                     PARTITION BY user_id ORDER BY clicked_at)
                   <= interval '30 minutes'
              THEN 0 ELSE 1 END AS is_new     -- first row: also 1
  FROM clicks
), numbered AS (
  SELECT user_id, clicked_at,
         sum(is_new) OVER (PARTITION BY user_id
                           ORDER BY clicked_at) AS session_no
  FROM flagged                    -- no ROWS: equal times stay together
)
SELECT user_id, session_no, min(clicked_at) AS starts,
       max(clicked_at) AS ends, count(*) AS clicks
FROM numbered
GROUP BY user_id, session_no
ORDER BY user_id, session_no;
-- [end solution]
