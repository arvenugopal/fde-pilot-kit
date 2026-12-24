-- [region segments]
WITH m AS (
  SELECT district,
    EXTRACT(EPOCH FROM sent_at - received_at) / 60 AS send,
    EXTRACT(EPOCH FROM moving_at - sent_at) / 60 AS leave,
    EXTRACT(EPOCH FROM arrived_at - moving_at) / 60 AS drive,
    EXTRACT(EPOCH FROM arrived_at - received_at) / 60 AS total
  FROM emergency_calls
  WHERE priority = 1
)
SELECT district,
  COUNT(*) AS calls,
  COUNT(*) FILTER (WHERE total IS NULL) AS no_arrival,
  COUNT(*) FILTER (WHERE LEAST(send, leave, drive) < 0) AS bad_clock,
  ROUND(AVG(send), 1) AS send,
  ROUND(AVG(leave), 1) AS leave,
  ROUND(AVG(drive), 1) AS drive,
  ROUND(AVG(send) FILTER (WHERE total > 12), 1) AS slow_send,
  ROUND(AVG(drive) FILTER (WHERE total > 12), 1) AS slow_drive,
  ROUND(PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY total)
        ::numeric, 1) AS p90
FROM m
GROUP BY district
ORDER BY p90 DESC NULLS LAST;
-- [end segments]
