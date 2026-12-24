-- [region setup]
CREATE TABLE customers (customer_id int PRIMARY KEY);
INSERT INTO customers VALUES (10), (11), (12);
CREATE TABLE orders (order_id int PRIMARY KEY, customer_id int,
                     status text, discount numeric);
INSERT INTO orders VALUES (1, 10,   'paid',      5),
                          (2, 10,   'cancelled', NULL),
                          (3, NULL, 'paid',      NULL),
                          (4, 11,   NULL,        15);
-- [end setup]

-- [region solution]
SELECT
  (SELECT count(*) FROM orders
    WHERE status <> 'cancelled')                 AS wrong_not_cancelled,
  (SELECT count(*) FROM orders
    WHERE status IS DISTINCT FROM 'cancelled')   AS not_cancelled,
  (SELECT round(avg(discount), 1) FROM orders)   AS avg_when_given,
  (SELECT round(avg(coalesce(discount, 0)), 1)
     FROM orders)                                AS avg_per_order;
-- [end solution]

-- [region trap]
SELECT customer_id FROM customers
WHERE customer_id NOT IN (SELECT customer_id FROM orders);
-- [end trap]

-- [region anti]
SELECT c.customer_id FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o
                  WHERE o.customer_id = c.customer_id);
-- [end anti]
