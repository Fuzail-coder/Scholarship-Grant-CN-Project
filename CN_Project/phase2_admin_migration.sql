-- =============================================================
--  Phase 2 admin dashboard: upgrade an EXISTING database in place
--  (keeps all your data). Run once:
--    psql -h 127.0.0.1 -U scholarship_user -d scholarship_db -f phase2_admin_migration.sql
--  A fresh install does not need this: schema.sql already has it.
-- =============================================================
BEGIN;

-- 1. New status "cancelled" (admin cancels a request)
ALTER TABLE application DROP CONSTRAINT IF EXISTS application_status_check;
ALTER TABLE application ADD CONSTRAINT application_status_check
    CHECK (status IN ('pending', 'under_review', 'approved', 'rejected', 'cancelled'));

-- 2. A document path may be NULL after an admin discards that file
ALTER TABLE merit_based_scholarship
    ALTER COLUMN id_file_path                  DROP NOT NULL,
    ALTER COLUMN transcript_file_path          DROP NOT NULL,
    ALTER COLUMN domicile_image_file_path      DROP NOT NULL,
    ALTER COLUMN photo_file_path               DROP NOT NULL,
    ALTER COLUMN intermediate_result_file_path DROP NOT NULL;

ALTER TABLE need_based_scholarship
    ALTER COLUMN id_file_path                   DROP NOT NULL,
    ALTER COLUMN financial_assistance_file_path DROP NOT NULL,
    ALTER COLUMN domicile_image_file_path       DROP NOT NULL,
    ALTER COLUMN transcript_file_path           DROP NOT NULL,
    ALTER COLUMN bank_statement_file_path       DROP NOT NULL,
    ALTER COLUMN photo_file_path                DROP NOT NULL;

-- 3. Questions and answers added by admins for the chatbot
CREATE TABLE IF NOT EXISTS chatbot_faq (
    faq_id      SERIAL        PRIMARY KEY,
    answer      TEXT          NOT NULL,
    questions   TEXT          NOT NULL,
    created_by  VARCHAR(150)  NOT NULL,
    updated_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

COMMIT;
