-- Run once against an existing employees table created before email was added.
-- Existing rows keep NULL until their real email addresses are backfilled.
ALTER TABLE employees
    ADD COLUMN email VARCHAR(254) NULL;

CREATE UNIQUE INDEX uq_employees_email
    ON employees (email);
