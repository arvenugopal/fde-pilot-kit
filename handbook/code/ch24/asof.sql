-- [region setup]
CREATE TABLE promo_plan (
  item     text NOT NULL,
  day      date NOT NULL,          -- the day of the promotion
  discount int  NOT NULL,          -- percent; 0 means cancelled
  known_at timestamptz NOT NULL,   -- when we received this version
  load_id  bigint GENERATED ALWAYS AS IDENTITY
);
-- [end setup]

-- [region asof]
SELECT DISTINCT ON (item, day) item, day, discount
FROM promo_plan
WHERE known_at <= %(forecast_time)s      -- only what we knew then
ORDER BY item, day, known_at DESC, load_id DESC;   -- newest of these
-- [end asof]
