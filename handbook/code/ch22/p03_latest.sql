-- [region setup]
CREATE TABLE shipment_events (event_id int PRIMARY KEY, shipment text,
                              status text, event_at timestamptz);
INSERT INTO shipment_events VALUES
  (1, 'S-1', 'packed',     '2026-12-20 08:00+00'),
  (2, 'S-1', 'in transit', '2026-12-20 17:00+00'),
  (3, 'S-2', 'packed',     '2026-12-21 09:00+00'),
  (4, 'S-2', 'in transit', '2026-12-21 09:00+00'),   -- same time
  (5, 'S-3', 'in transit', '2026-12-22 10:00+00'),
  (6, 'S-3', 'packed',     NULL);                    -- time unknown
-- [end setup]

-- [region solution]
SELECT shipment, status, event_at
FROM (SELECT e.*, row_number() OVER (
               PARTITION BY shipment
               ORDER BY event_at DESC NULLS LAST, event_id DESC) AS rn
      FROM shipment_events e) ranked
WHERE rn = 1
ORDER BY shipment;
-- [end solution]

-- [region distinct_on]
SELECT DISTINCT ON (shipment) shipment, status, event_at
FROM shipment_events
ORDER BY shipment, event_at DESC NULLS LAST, event_id DESC;
-- [end distinct_on]

-- [region trap]
SELECT e.shipment, e.status
FROM shipment_events e
JOIN (SELECT shipment, max(event_at) AS event_at
      FROM shipment_events GROUP BY shipment) m
  USING (shipment, event_at)
ORDER BY e.shipment, e.event_id;
-- [end trap]
