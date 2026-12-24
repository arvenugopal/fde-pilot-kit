-- [region setup]
CREATE TABLE sales (region text, product text, revenue int);
INSERT INTO sales VALUES
  ('north', 'drill', 900), ('north', 'saw', 700),
  ('north', 'hammer', 700), ('north', 'nails', 300),
  ('south', 'paint', 500), ('south', 'brush', 200);
-- [end setup]

-- [region solution]
WITH ranked AS (
  SELECT region, product, revenue,
         row_number() OVER w AS row_number,
         rank()       OVER w AS rank,
         dense_rank() OVER w AS dense_rank
  FROM sales
  WINDOW w AS (PARTITION BY region ORDER BY revenue DESC)
)
SELECT * FROM ranked
WHERE rank <= 2
ORDER BY region, revenue DESC, product;
-- [end solution]

-- [region qualify]
SELECT region, product, revenue
FROM sales
QUALIFY rank() OVER (PARTITION BY region ORDER BY revenue DESC) <= 2
ORDER BY region, revenue DESC, product;
-- [end qualify]
