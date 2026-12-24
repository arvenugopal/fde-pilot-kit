-- [region setup]
CREATE TABLE logins (user_id int, login_at timestamp);
INSERT INTO logins VALUES
  (1, '2026-12-01 09:00'), (1, '2026-12-02 08:00'),
  (1, '2026-12-02 18:00'),                           -- same day twice
  (1, '2026-12-03 08:00'),
  (1, '2026-12-05 08:00'),
  (2, '2026-12-30 10:00'), (2, '2026-12-31 10:00'),
  (2, '2027-01-01 10:00'), (2, '2027-01-02 10:00');
-- [end setup]

-- [region steps]
WITH days AS (
  SELECT DISTINCT user_id, login_at::date AS day FROM logins
)
SELECT user_id, day,
       row_number() OVER w            AS n,
       day - (row_number() OVER w)::int AS island
FROM days
WHERE user_id = 1
WINDOW w AS (PARTITION BY user_id ORDER BY day)
ORDER BY day;
-- [end steps]

-- [region solution]
WITH days AS (                -- one row per user and day
  SELECT DISTINCT user_id, login_at::date AS day FROM logins
), marked AS (
  SELECT user_id, day,
         day - (row_number() OVER (PARTITION BY user_id
                                   ORDER BY day))::int AS island
  FROM days
), streaks AS (
  SELECT user_id, min(day) AS first_day, max(day) AS last_day,
         count(*) AS days
  FROM marked
  GROUP BY user_id, island
)
SELECT DISTINCT ON (user_id) *
FROM streaks
ORDER BY user_id, days DESC, first_day DESC;
-- [end solution]
