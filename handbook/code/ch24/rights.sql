-- [region setup]
CREATE TABLE chunks (
  id int PRIMARY KEY, doc_id text, patient_id int, doc_date date,
  text text, sensitive boolean NOT NULL DEFAULT false
);
CREATE TABLE treats (
  user_id text, patient_id int, valid_from timestamptz NOT NULL,
  valid_to timestamptz               -- empty: the treatment goes on
);
-- [end setup]

-- [region rights]
SELECT c.doc_id, c.doc_date, c.text
FROM chunks c
WHERE c.patient_id = %(open_patient)s
  AND (NOT c.sensitive OR %(may_see_sensitive)s)
  AND EXISTS (SELECT 1 FROM treats t
              WHERE t.patient_id = c.patient_id
                AND t.user_id = %(user_from_login)s
                AND t.valid_from <= now()
                AND (t.valid_to IS NULL OR now() < t.valid_to))
ORDER BY c.doc_date DESC;
-- [end rights]
