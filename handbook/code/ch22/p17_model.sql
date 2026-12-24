-- [region setup]
CREATE TABLE dim_customer (         -- one row per customer version
  customer_sk int PRIMARY KEY,      -- surrogate key, made by us
  customer_id text NOT NULL,        -- business key from the source
  city text NOT NULL,
  valid_from date NOT NULL,
  valid_to   date NOT NULL,         -- first day it is NOT valid
  UNIQUE (customer_id, valid_from));
CREATE TABLE fact_order_line (      -- grain: one row per order line
  order_id int, line_no int, customer_sk int NOT NULL
    REFERENCES dim_customer,
  order_day date NOT NULL, qty int NOT NULL, net_cents int NOT NULL,
  PRIMARY KEY (order_id, line_no));
CREATE TABLE fact_return (          -- grain: one row per return booking
  return_id int PRIMARY KEY, order_id int NOT NULL,
  line_no int NOT NULL, return_day date NOT NULL, qty int NOT NULL,
  FOREIGN KEY (order_id, line_no) REFERENCES fact_order_line);
-- [end setup]

-- [region rows]
INSERT INTO dim_customer VALUES
  (1, 'C-7', 'Mannheim', '2020-01-01', '2026-11-01'),
  (2, 'C-7', 'Dresden',  '2026-11-01', '9999-12-31');
INSERT INTO fact_order_line
SELECT o.order_id, 1, d.customer_sk, o.day, 1, o.net_cents
FROM (VALUES (501, 'C-7', DATE '2026-10-31', 4000),
             (502, 'C-7', DATE '2026-11-01', 2500))
     AS o (order_id, customer_id, day, net_cents)
JOIN dim_customer d ON d.customer_id = o.customer_id
 AND o.day >= d.valid_from AND o.day < d.valid_to;
-- [end rows]

-- [region solution]
SELECT d.city, count(*) AS lines,
       round(sum(f.net_cents) / 100.0, 2) AS net_eur
FROM fact_order_line f JOIN dim_customer d USING (customer_sk)
GROUP BY d.city ORDER BY d.city;
-- [end solution]
