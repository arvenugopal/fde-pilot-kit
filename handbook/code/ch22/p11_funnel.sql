-- [region setup]
CREATE TABLE events (user_id int, event text, event_at timestamptz);
INSERT INTO events VALUES
  (1, 'visit', '2026-11-01 10:00+00'), (1, 'cart', '2026-11-01 10:05+00'),
  (1, 'buy',   '2026-11-02 09:00+00'),
  (2, 'visit', '2026-11-01 11:00+00'), (2, 'cart', '2026-11-01 11:02+00'),
  (3, 'visit', '2026-11-03 08:00+00'),
  (4, 'buy',   '2026-11-01 08:00+00'),    -- bought before the visit
  (4, 'visit', '2026-11-04 08:00+00'),
  (5, 'visit', '2026-11-01 08:00+00'), (5, 'cart', '2026-11-01 08:01+00'),
  (5, 'buy',   '2026-11-20 08:00+00');    -- 19 days later
-- [end setup]

-- [region trap]
SELECT count(DISTINCT user_id) FILTER (WHERE event = 'visit') AS visit,
       count(DISTINCT user_id) FILTER (WHERE event = 'cart')  AS cart,
       count(DISTINCT user_id) FILTER (WHERE event = 'buy')   AS buy
FROM events;
-- [end trap]

-- [region solution]
WITH visit AS (
  SELECT user_id, min(event_at) AS seen_at
  FROM events WHERE event = 'visit' GROUP BY user_id
), cart AS (                  -- first cart after the first visit
  SELECT v.user_id, min(e.event_at) AS seen_at
  FROM visit v JOIN events e USING (user_id)
  WHERE e.event = 'cart' AND e.event_at >= v.seen_at
    AND e.event_at < v.seen_at + interval '7 days'
  GROUP BY v.user_id
), buy AS (                   -- first purchase after that cart
  SELECT c.user_id, min(e.event_at) AS seen_at
  FROM cart c JOIN visit v USING (user_id)
  JOIN events e USING (user_id)
  WHERE e.event = 'buy' AND e.event_at >= c.seen_at
    AND e.event_at < v.seen_at + interval '7 days'
  GROUP BY c.user_id
), steps AS (
  SELECT 1 AS step, 'visit' AS name, count(*) AS users FROM visit
  UNION ALL SELECT 2, 'cart', count(*) FROM cart
  UNION ALL SELECT 3, 'buy', count(*) FROM buy
)
SELECT name, users,
       round(100.0 * users / nullif(first_value(users)
             OVER (ORDER BY step), 0), 1) AS pct_of_start,
       round(100.0 * users / nullif(lag(users)
             OVER (ORDER BY step), 0), 1) AS pct_of_previous
FROM steps ORDER BY step;
-- [end solution]
