-- [region setup]
CREATE TABLE orders (order_id int GENERATED ALWAYS AS IDENTITY
                       PRIMARY KEY,
                     customer_id int NOT NULL,
                     ordered_at timestamptz NOT NULL);
CREATE TABLE returns (return_id int GENERATED ALWAYS AS IDENTITY
                        PRIMARY KEY,
                      order_id int NOT NULL REFERENCES orders,
                      returned_at timestamptz NOT NULL);
-- Customers 1 to 4 order on different days in August.
INSERT INTO orders (customer_id, ordered_at)
SELECT c.id, timestamptz '2026-08-01 10:00+00' + n * interval '1 day'
FROM (VALUES (1, 10), (2, 10), (3, 1), (4, 6)) AS c (id, orders)
CROSS JOIN LATERAL generate_series(1, c.orders) AS n;
-- Customer 5: first and last hour of the quarter, Berlin time.
INSERT INTO orders (customer_id, ordered_at) VALUES
  (5, '2026-07-01 00:30 Europe/Berlin'),
  (5, '2026-08-10 12:00+00'), (5, '2026-08-11 12:00+00'),
  (5, '2026-08-12 12:00+00'), (5, '2026-09-30 23:30 Europe/Berlin');
-- Customer 6: first hour of the NEXT quarter, Berlin time.
INSERT INTO orders (customer_id, ordered_at)
SELECT 6, '2026-10-01 00:10 Europe/Berlin'::timestamptz
FROM generate_series(1, 5);
-- How many of the first orders of each customer came back?
INSERT INTO returns (order_id, returned_at)
SELECT order_id, ordered_at + interval '9 days'
FROM (SELECT o.*, row_number() OVER (PARTITION BY customer_id
                                     ORDER BY ordered_at, order_id) AS n
      FROM orders o) x
JOIN (VALUES (1, 4), (2, 3), (3, 1), (4, 1), (5, 2), (6, 5))
     AS r (customer_id, returned) USING (customer_id)
WHERE n <= returned;
-- Customer 4 sent one order back in three parcels.
INSERT INTO returns (order_id, returned_at)
SELECT r.order_id, r.returned_at + interval '1 day'
FROM returns r JOIN orders o USING (order_id)
CROSS JOIN generate_series(1, 2)
WHERE o.customer_id = 4;
-- [end setup]

-- [region trap]
SELECT o.customer_id
FROM orders o
LEFT JOIN returns r ON r.order_id = o.order_id
WHERE o.ordered_at BETWEEN '2026-07-01' AND '2026-09-30'
GROUP BY o.customer_id
HAVING count(r.return_id) / count(*) > 0.30;
-- [end trap]

-- [region trap2]
SELECT o.customer_id,
       round(1.0 * count(r.return_id) / count(*), 3) AS rate
FROM orders o
LEFT JOIN returns r ON r.order_id = o.order_id
WHERE o.ordered_at BETWEEN '2026-07-01' AND '2026-09-30'
GROUP BY o.customer_id
HAVING 1.0 * count(r.return_id) / count(*) > 0.30
ORDER BY o.customer_id;
-- [end trap2]

-- [region solution]
WITH quarter AS (
  SELECT (date_trunc('quarter', today) - interval '3 months')
           AT TIME ZONE 'Europe/Berlin' AS starts,
         date_trunc('quarter', today)
           AT TIME ZONE 'Europe/Berlin' AS ends
  FROM (VALUES (timestamp '2026-12-23')) AS t (today)
  -- live: VALUES (now() AT TIME ZONE 'Europe/Berlin')
), order_flags AS (      -- grain: one row per order
  SELECT o.order_id, o.customer_id,
         EXISTS (SELECT 1 FROM returns r
                 WHERE r.order_id = o.order_id) AS came_back
  FROM orders o
  CROSS JOIN quarter q
  WHERE o.ordered_at >= q.starts AND o.ordered_at < q.ends
), per_customer AS (     -- grain: one row per customer
  SELECT customer_id, count(*) AS orders,
         count(*) FILTER (WHERE came_back) AS returned
  FROM order_flags
  GROUP BY customer_id
)
SELECT customer_id, orders, returned,
       round(100.0 * returned / orders, 1) AS return_pct,
       orders < 5 AS small_sample
FROM per_customer
WHERE returned > 0.30 * orders
ORDER BY small_sample, return_pct DESC, customer_id;
-- [end solution]
