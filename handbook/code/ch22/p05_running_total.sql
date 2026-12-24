-- [region setup]
CREATE TABLE bookings (booking_id int PRIMARY KEY, day date,
                       amount int);
INSERT INTO bookings VALUES (1, '2026-12-01', 100),
                            (2, '2026-12-02', 50),
                            (3, '2026-12-02', -30),
                            (4, '2026-12-05', 80);
-- [end setup]

-- [region solution]
SELECT day, booking_id, amount,
       sum(amount) OVER (ORDER BY day, booking_id
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS balance,
       sum(amount) OVER (ORDER BY day)            AS default_frame,
       sum(amount) OVER (ORDER BY day
         RANGE BETWEEN interval '2 days' PRECEDING
                   AND CURRENT ROW)               AS last_3_days
FROM bookings
ORDER BY day, booking_id;
-- [end solution]
