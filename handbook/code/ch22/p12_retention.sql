-- [region setup]
CREATE TABLE users (user_id int PRIMARY KEY, signup date);
INSERT INTO users VALUES (1, '2026-09-03'), (2, '2026-09-20'),
  (3, '2026-09-30'), (4, '2026-10-01'), (5, '2026-10-15'),
  (6, '2026-11-02');
CREATE TABLE activity (user_id int, day date);
INSERT INTO activity VALUES
  (1, '2026-09-03'), (1, '2026-10-05'), (1, '2026-10-06'),
  (1, '2026-11-11'), (2, '2026-09-20'), (2, '2026-10-02'),
  (3, '2026-09-30'), (4, '2026-10-01'), (4, '2026-11-20'),
  (5, '2026-10-15'), (6, '2026-11-02');
-- [end setup]

-- [region solution]
WITH cohort AS (
  SELECT user_id, date_trunc('month', signup::timestamp) AS month
  FROM users
), size AS (                  -- the denominator: everybody who joined
  SELECT month, count(*) AS users FROM cohort GROUP BY month
), active AS (                -- one row per user and active month
  SELECT DISTINCT user_id, date_trunc('month', day::timestamp) AS month
  FROM activity
), grid AS (                  -- every cohort with every offset 0 to 2
  SELECT s.month, s.users, k,
         s.month + k * interval '1 month' AS target
  FROM size s CROSS JOIN generate_series(0, 2) AS k
)
SELECT to_char(g.month, 'YYYY-MM') AS cohort, g.users, g.k AS month_no,
       CASE WHEN g.target < timestamp '2026-12-01'   -- finished months
            THEN round(100.0 * count(a.user_id) / g.users, 0)
       END AS retained_pct
FROM grid g
LEFT JOIN cohort c ON c.month = g.month
LEFT JOIN active a ON a.user_id = c.user_id AND a.month = g.target
GROUP BY g.month, g.users, g.k, g.target
ORDER BY g.month, g.k;
-- [end solution]
