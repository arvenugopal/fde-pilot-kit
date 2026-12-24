-- [region setup]
CREATE TABLE orders (order_id int PRIMARY KEY, ordered_at timestamptz);
INSERT INTO orders VALUES
  (1, '2026-10-24 21:59+00'),    -- Berlin: 24 Oct, 23:59
  (2, '2026-10-24 22:00+00'),    -- Berlin: 25 Oct, 00:00
  (3, '2026-10-25 12:00+00'),    -- Berlin: 25 Oct, 13:00
  (4, '2026-10-25 22:59+00'),    -- Berlin: 25 Oct, 23:59
  (5, '2026-10-25 23:00+00');    -- Berlin: 26 Oct, 00:00
-- [end setup]

-- [region solution]
SELECT (ordered_at AT TIME ZONE 'Europe/Berlin')::date AS berlin_day,
       count(*) AS orders,
       array_agg(order_id ORDER BY ordered_at) AS ids
FROM orders
GROUP BY 1
ORDER BY 1;
-- [end solution]

-- [region range]
SELECT order_id
FROM orders
WHERE ordered_at >= timestamp '2026-10-25' AT TIME ZONE 'Europe/Berlin'
  AND ordered_at <  timestamp '2026-10-26' AT TIME ZONE 'Europe/Berlin'
ORDER BY order_id;
-- [end range]

-- [region length]
SELECT round(extract(epoch FROM
         timestamp '2026-10-26' AT TIME ZONE 'Europe/Berlin'
       - timestamp '2026-10-25' AT TIME ZONE 'Europe/Berlin')
       / 3600) AS hours_on_25_oct;
-- [end length]

-- [region trap]
SELECT ordered_at::date AS utc_day, count(*) AS orders,
       array_agg(order_id ORDER BY ordered_at) AS ids
FROM orders GROUP BY 1 ORDER BY 1;
-- [end trap]
