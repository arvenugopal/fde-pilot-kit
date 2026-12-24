-- [region setup]
CREATE TABLE contacts (id int PRIMARY KEY, email text, name text,
                       updated_at date);
INSERT INTO contacts VALUES
  (1, 'ana@acme.example',   'Ana K.',  '2026-01-10'),
  (2, 'Ana@Acme.example ',  'Ana Kim', '2026-09-01'),
  (3, 'bo@acme.example',    'Bo',      '2026-03-03'),
  (4, NULL,                 'Chen',    '2026-04-04'),
  (5, NULL,                 'Dora',    '2026-05-05'),
  (6, '',                   'Emil',    '2026-06-06'),
  (7, '',                   'Finn',    '2026-07-07');
-- [end setup]

-- [region find]
SELECT lower(trim(email)) AS clean_email, count(*) AS n,
       array_agg(id ORDER BY updated_at DESC, id DESC) AS ids
FROM contacts
WHERE trim(email) <> ''           -- also drops NULL
GROUP BY lower(trim(email))
HAVING count(*) > 1;
-- [end find]

-- [region delete]
DELETE FROM contacts
WHERE id IN (
  SELECT id
  FROM (SELECT id, row_number() OVER (
                 PARTITION BY lower(trim(email))
                 ORDER BY updated_at DESC, id DESC) AS rn
        FROM contacts
        WHERE trim(email) <> '') d      -- keep contacts without e-mail
  WHERE rn > 1)
RETURNING id, name;
-- [end delete]

-- [region prevent]
CREATE UNIQUE INDEX one_contact_per_email
  ON contacts (lower(trim(email)))
  WHERE trim(email) <> '';
-- [end prevent]
