-- [region setup]
CREATE TABLE requests (server text, ms int);
INSERT INTO requests
SELECT 'busy', 100 + n FROM generate_series(1, 95) AS n;
INSERT INTO requests SELECT 'busy', 2000 FROM generate_series(1, 5);
INSERT INTO requests VALUES ('quiet', 90), ('quiet', 4000);
-- [end setup]

-- [region solution]
SELECT CASE WHEN grouping(server) = 1 THEN 'ALL' ELSE server END
         AS server, count(*) AS n,
       round(avg(ms)) AS avg,
       percentile_cont(0.5)  WITHIN GROUP (ORDER BY ms) AS p50,
       percentile_cont(0.95) WITHIN GROUP (ORDER BY ms)
         ::numeric(9, 2) AS p95_cont,
       percentile_disc(0.95) WITHIN GROUP (ORDER BY ms) AS p95_disc
FROM requests
GROUP BY ROLLUP (server)
ORDER BY grouping(server), server;
-- [end solution]
