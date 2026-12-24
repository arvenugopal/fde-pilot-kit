-- [region setup]
CREATE TABLE big_orders (order_id int PRIMARY KEY, customer_id int,
                         status text, created_at timestamp, total int);
INSERT INTO big_orders
SELECT n, n % 50000,
       CASE WHEN n % 20 = 0 THEN 'open' ELSE 'closed' END,
       timestamp '2026-01-01' + (n * 31.0) * interval '1 second',
       n % 997
FROM generate_series(1, 1000000) AS n;
ANALYZE big_orders;                       -- fresh table statistics
SET max_parallel_workers_per_gather = 0;  -- one process: short plans
-- [end setup]

-- [region slow]
SELECT order_id, total
FROM big_orders
WHERE status = 'open' AND date(created_at) = DATE '2026-10-05';
-- [end slow]

-- [region index]
CREATE INDEX orders_status_created
  ON big_orders (status, created_at);
-- [end index]

-- [region expression]
CREATE INDEX orders_status_day
  ON big_orders (status, date(created_at));
-- [end expression]

-- [region fast]
SELECT order_id, total
FROM big_orders
WHERE status = 'open'
  AND created_at >= DATE '2026-10-05'
  AND created_at <  DATE '2026-10-06';
-- [end fast]
