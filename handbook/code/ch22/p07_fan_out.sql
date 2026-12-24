-- [region setup]
CREATE TABLE orders (order_id int PRIMARY KEY, shipping int);
CREATE TABLE items (order_id int, sku text, price int);
CREATE TABLE payments (order_id int, paid int);
INSERT INTO orders VALUES (1, 10), (2, 10), (3, 10);
INSERT INTO items VALUES (1, 'saw', 60), (1, 'nails', 30),
                         (2, 'drill', 90);
INSERT INTO payments VALUES (1, 50), (1, 50), (2, 100);
-- [end setup]

-- [region trap]
SELECT o.order_id, sum(i.price) + sum(o.shipping) AS total,
       sum(p.paid) AS paid
FROM orders o
LEFT JOIN items i USING (order_id)
LEFT JOIN payments p USING (order_id)
GROUP BY o.order_id ORDER BY o.order_id;
-- [end trap]

-- [region solution]
WITH item_sum AS (            -- one row per order
  SELECT order_id, sum(price) AS goods FROM items GROUP BY order_id
), paid_sum AS (              -- one row per order
  SELECT order_id, sum(paid) AS paid FROM payments GROUP BY order_id
)
SELECT o.order_id,
       coalesce(i.goods, 0) + o.shipping AS total,
       coalesce(p.paid, 0)               AS paid
FROM orders o
LEFT JOIN item_sum i USING (order_id)
LEFT JOIN paid_sum p USING (order_id)
ORDER BY o.order_id;
-- [end solution]
