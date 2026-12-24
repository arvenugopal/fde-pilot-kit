-- [region setup]
CREATE TABLE transactions (tx_id int PRIMARY KEY, user_id int,
                           amount int, status text);
INSERT INTO transactions VALUES
  (1, 7, 40, 'paid'), (2, 7, 15, 'paid'),
  (3, 8, 60, 'paid'), (4, 8, 60, 'failed'),
  (5, 9, 20, 'paid'), (6, 9, -20, 'refund'),
  (7, NULL, 5, 'paid'), (8, NULL, 9, 'paid');     -- guest checkout
-- [end setup]

-- [region solution]
SELECT user_id, count(*) AS paid_transactions
FROM transactions
WHERE status = 'paid' AND user_id IS NOT NULL
GROUP BY user_id
HAVING count(*) > 1
ORDER BY user_id;
-- [end solution]

-- [region trap]
SELECT user_id, count(*) AS transactions
FROM transactions
GROUP BY user_id
HAVING count(*) > 1
ORDER BY user_id;
-- [end trap]
