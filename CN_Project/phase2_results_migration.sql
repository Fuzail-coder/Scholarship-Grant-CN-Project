-- =============================================================
--  Phase 2: deadline, number of scholarships, automatic results.
--  Upgrades an EXISTING database (keeps your data). Run once, AFTER
--  phase2_admin_migration.sql:
--    psql -h 127.0.0.1 -U scholarship_user -d scholarship_db -f phase2_results_migration.sql
--  A fresh install does not need this: schema.sql + seed.sql have it.
-- =============================================================
BEGIN;

-- 1. Monthly family income (PKR) for need based ranking
ALTER TABLE scholarships ADD COLUMN IF NOT EXISTS family_income INTEGER CHECK (family_income >= 0);
UPDATE scholarships SET family_income = 45000 WHERE scholarship_id = 'SCH-004' AND family_income IS NULL;
UPDATE scholarships SET family_income = 30000 WHERE scholarship_id = 'SCH-005' AND family_income IS NULL;

-- 2. Settings (one row). Change the values later on the admin dashboard.
CREATE TABLE IF NOT EXISTS portal_settings (
    id                    SMALLINT     PRIMARY KEY CHECK (id = 1),
    application_deadline  TIMESTAMPTZ  NOT NULL,
    merit_seats           INTEGER      NOT NULL CHECK (merit_seats >= 0),
    need_seats            INTEGER      NOT NULL CHECK (need_seats >= 0),
    results_published_at  TIMESTAMPTZ
);
INSERT INTO portal_settings (id, application_deadline, merit_seats, need_seats)
VALUES (1, '2027-01-31 23:59:59+05', 2, 1)
ON CONFLICT (id) DO NOTHING;

-- 3. Before the deadline a request is only 'pending' (Submitted) or 'cancelled'.
--    Old test statuses go back to pending; results are worked out at the deadline.
UPDATE application SET status = 'pending'
WHERE status IN ('under_review', 'approved', 'rejected');

COMMIT;
