-- =============================================================================
-- Script: 02_create_tables.sql (scholarship_db)
-- Purpose: Create all eight tables, constraints, and indexes for scholarship_db
--          in dependency order.
--
-- Execution:
--   Connect directly to scholarship_db before running this script:
--     psql -U postgres -d scholarship_db -f database/scholarship_db/02_create_tables.sql
--
-- Design Notes:
--   - All primary keys use UUID with gen_random_uuid() defaults (except 1:1
--     extension tables whose PK is also an FK to student_accounts.account_id).
--   - Cross-database relation: student_accounts.university_roll_no matches
--     university_db.university_students.university_roll_no at the application
--     layer; PostgreSQL does not support cross-database foreign keys.
--   - ON DELETE RESTRICT is used for critical account, application, document,
--     and allocation relationships to prevent accidental cascade deletion of
--     audit/financial records. Soft deactivation (account_status / is_active)
--     should be used instead.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Table 2: student_accounts
-- Stores student portal login credentials and roll number mapping.
-- No role column (students and admins live in separate tables).
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS student_accounts (
    account_id         UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    cnic               VARCHAR(13)  NOT NULL UNIQUE,
    university_roll_no VARCHAR(30)  NOT NULL UNIQUE,
    password_hash      VARCHAR(255) NOT NULL,
    account_status     VARCHAR(20)  NOT NULL DEFAULT 'active',
    created_at         TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at         TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_student_accounts_cnic_format
        CHECK (cnic ~ '^[0-9]{13}$'),
    CONSTRAINT chk_student_accounts_roll_not_blank
        CHECK (char_length(btrim(university_roll_no)) > 0),
    CONSTRAINT chk_student_accounts_password_not_blank
        CHECK (char_length(btrim(password_hash)) > 0),
    CONSTRAINT chk_student_accounts_status
        CHECK (account_status IN ('active', 'inactive', 'suspended', 'pending')),
    CONSTRAINT chk_student_accounts_timestamps
        CHECK (updated_at >= created_at)
);

CREATE INDEX IF NOT EXISTS idx_student_accounts_status
    ON student_accounts (account_status);

COMMENT ON TABLE student_accounts IS
    'Student portal authentication accounts. Links to university_db.university_students via university_roll_no at the application layer.';
COMMENT ON COLUMN student_accounts.cnic IS
    '13-digit national identity number without dashes used for student portal login.';
COMMENT ON COLUMN student_accounts.university_roll_no IS
    'Verified university roll number matching university_db.university_students.university_roll_no (application-enforced cross-DB reference).';

-- -----------------------------------------------------------------------------
-- Table 3: admin_accounts
-- Stores administrator login accounts separately from students.
-- No role column.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS admin_accounts (
    admin_id      UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    username      VARCHAR(50)  NOT NULL UNIQUE,
    email         VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    is_active     BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_admin_accounts_username_not_blank
        CHECK (char_length(btrim(username)) > 0),
    CONSTRAINT chk_admin_accounts_email_format
        CHECK (POSITION('@' IN email) > 1),
    CONSTRAINT chk_admin_accounts_password_not_blank
        CHECK (char_length(btrim(password_hash)) > 0)
);

CREATE INDEX IF NOT EXISTS idx_admin_accounts_is_active
    ON admin_accounts (is_active);

COMMENT ON TABLE admin_accounts IS
    'Administrator accounts for reviewing scholarship applications and managing scholarships.';

-- -----------------------------------------------------------------------------
-- Table 4: student_profiles
-- One-to-one extension of student_accounts for personal & domicile info.
-- No description column.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS student_profiles (
    account_id        UUID         PRIMARY KEY,
    domicile_district VARCHAR(100),
    domicile_province VARCHAR(100),
    permanent_address TEXT,
    current_address   TEXT,
    marital_status    VARCHAR(20),
    family_members    INTEGER,

    CONSTRAINT fk_student_profiles_account
        FOREIGN KEY (account_id)
        REFERENCES student_accounts (account_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_student_profiles_marital_status
        CHECK (
            marital_status IS NULL
            OR marital_status IN ('single', 'married', 'divorced', 'widowed')
        ),
    CONSTRAINT chk_student_profiles_family_members
        CHECK (family_members IS NULL OR family_members >= 1)
);

CREATE INDEX IF NOT EXISTS idx_student_profiles_domicile
    ON student_profiles (domicile_province, domicile_district);

COMMENT ON TABLE student_profiles IS
    'One-to-one student domicile and address profile extending student_accounts.';

-- -----------------------------------------------------------------------------
-- Table 5: student_financial_info
-- One-to-one extension of student_accounts for family financial information.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS student_financial_info (
    account_id            UUID           PRIMARY KEY,
    monthly_family_income NUMERIC(12, 2),
    annual_family_income  NUMERIC(12, 2),
    father_occupation     VARCHAR(100),
    mother_occupation     VARCHAR(100),
    earning_members       INTEGER,
    dependents            INTEGER,
    owns_house            BOOLEAN,
    other_scholarship     BOOLEAN,

    CONSTRAINT fk_student_financial_info_account
        FOREIGN KEY (account_id)
        REFERENCES student_accounts (account_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_student_financial_monthly_income
        CHECK (monthly_family_income IS NULL OR monthly_family_income >= 0),
    CONSTRAINT chk_student_financial_annual_income
        CHECK (annual_family_income IS NULL OR annual_family_income >= 0),
    CONSTRAINT chk_student_financial_earning_members
        CHECK (earning_members IS NULL OR earning_members >= 0),
    CONSTRAINT chk_student_financial_dependents
        CHECK (dependents IS NULL OR dependents >= 0)
);

CREATE INDEX IF NOT EXISTS idx_student_financial_annual_income
    ON student_financial_info (annual_family_income);

COMMENT ON TABLE student_financial_info IS
    'One-to-one family financial information extending student_accounts for need-based scholarship evaluation.';

-- -----------------------------------------------------------------------------
-- Table 6: scholarships
-- Stores scholarship opportunities created and managed by administrators.
-- No description column.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS scholarships (
    scholarship_id        UUID           PRIMARY KEY DEFAULT gen_random_uuid(),
    scholarship_name      VARCHAR(150)   NOT NULL,
    eligibility_criteria  TEXT,
    minimum_cgpa          NUMERIC(3, 2),
    maximum_family_income NUMERIC(12, 2),
    scholarship_amount    NUMERIC(12, 2),
    application_deadline  DATE,
    available_slots       INTEGER,
    scholarship_status    VARCHAR(20)    NOT NULL DEFAULT 'open',

    CONSTRAINT chk_scholarships_name_not_blank
        CHECK (char_length(btrim(scholarship_name)) > 0),
    CONSTRAINT chk_scholarships_min_cgpa_range
        CHECK (minimum_cgpa IS NULL OR (minimum_cgpa >= 0.00 AND minimum_cgpa <= 4.00)),
    CONSTRAINT chk_scholarships_max_income_non_negative
        CHECK (maximum_family_income IS NULL OR maximum_family_income >= 0),
    CONSTRAINT chk_scholarships_amount_positive
        CHECK (scholarship_amount IS NULL OR scholarship_amount > 0),
    CONSTRAINT chk_scholarships_slots_non_negative
        CHECK (available_slots IS NULL OR available_slots >= 0),
    CONSTRAINT chk_scholarships_status
        CHECK (scholarship_status IN ('draft', 'open', 'closed', 'archived'))
);

CREATE INDEX IF NOT EXISTS idx_scholarships_status
    ON scholarships (scholarship_status);

CREATE INDEX IF NOT EXISTS idx_scholarships_deadline
    ON scholarships (application_deadline);

COMMENT ON TABLE scholarships IS
    'Scholarship programs offered through the portal with eligibility thresholds and slot limits.';

-- -----------------------------------------------------------------------------
-- Table 7: applications
-- Stores student applications for scholarships and admin review outcomes.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS applications (
    application_id     UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id         UUID        NOT NULL,
    scholarship_id     UUID        NOT NULL,
    application_date   TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    application_status VARCHAR(30) NOT NULL DEFAULT 'submitted',
    admin_remarks      TEXT,
    reviewed_by        UUID,
    reviewed_at        TIMESTAMP,

    CONSTRAINT fk_applications_account
        FOREIGN KEY (account_id)
        REFERENCES student_accounts (account_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_applications_scholarship
        FOREIGN KEY (scholarship_id)
        REFERENCES scholarships (scholarship_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    -- Nullable FK: ON DELETE SET NULL preserves application history if an admin record is ever removed
    CONSTRAINT fk_applications_reviewed_by
        FOREIGN KEY (reviewed_by)
        REFERENCES admin_accounts (admin_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE,
    -- Prevent duplicate applications by the same student for the same scholarship
    CONSTRAINT uq_applications_account_scholarship
        UNIQUE (account_id, scholarship_id),
    CONSTRAINT chk_applications_status
        CHECK (
            application_status IN ('submitted', 'under_review', 'approved', 'rejected', 'withdrawn')
        ),
    CONSTRAINT chk_applications_reviewed_at_order
        CHECK (reviewed_at IS NULL OR reviewed_at >= application_date)
);

CREATE INDEX IF NOT EXISTS idx_applications_account_id
    ON applications (account_id);

CREATE INDEX IF NOT EXISTS idx_applications_scholarship_id
    ON applications (scholarship_id);

CREATE INDEX IF NOT EXISTS idx_applications_status
    ON applications (application_status);

CREATE INDEX IF NOT EXISTS idx_applications_reviewed_by
    ON applications (reviewed_by);

COMMENT ON TABLE applications IS
    'Student scholarship applications linking student_accounts to scholarships and optional admin_accounts reviewers.';

-- -----------------------------------------------------------------------------
-- Table 8: application_documents
-- Stores metadata and secure filesystem paths for uploaded supporting documents.
-- Intentionally omits uploaded_at and stores no binary file contents in the DB.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS application_documents (
    document_id         UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    application_id      UUID         NOT NULL,
    document_type       VARCHAR(50)  NOT NULL,
    file_name           VARCHAR(255) NOT NULL,
    file_path           TEXT         NOT NULL,
    mime_type           VARCHAR(100),
    verification_status VARCHAR(30)  NOT NULL DEFAULT 'pending',

    CONSTRAINT fk_application_documents_application
        FOREIGN KEY (application_id)
        REFERENCES applications (application_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_application_documents_type
        CHECK (
            document_type IN (
                'matric_certificate',
                'intermediate_certificate',
                'bank_statement',
                'income_certificate',
                'domicile_certificate',
                'cnic_copy',
                'utility_bill',
                'other'
            )
        ),
    CONSTRAINT chk_application_documents_file_name_not_blank
        CHECK (char_length(btrim(file_name)) > 0),
    CONSTRAINT chk_application_documents_file_path_not_blank
        CHECK (char_length(btrim(file_path)) > 0),
    CONSTRAINT chk_application_documents_verification_status
        CHECK (verification_status IN ('pending', 'verified', 'rejected'))
);

CREATE INDEX IF NOT EXISTS idx_application_documents_application_id
    ON application_documents (application_id);

CREATE INDEX IF NOT EXISTS idx_application_documents_verification_status
    ON application_documents (verification_status);

COMMENT ON TABLE application_documents IS
    'Metadata and secure storage paths for documents uploaded with a scholarship application (no binary blobs stored in PostgreSQL).';

-- -----------------------------------------------------------------------------
-- Table 9: scholarship_allocations
-- Stores scholarship award and disbursement status (at most one per application).
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS scholarship_allocations (
    allocation_id     UUID           PRIMARY KEY DEFAULT gen_random_uuid(),
    application_id    UUID           NOT NULL UNIQUE,
    allocated_amount  NUMERIC(12, 2),
    allocation_date   DATE           DEFAULT CURRENT_DATE,
    payment_status    VARCHAR(30)    DEFAULT 'pending',
    payment_reference VARCHAR(100),

    CONSTRAINT fk_scholarship_allocations_application
        FOREIGN KEY (application_id)
        REFERENCES applications (application_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_scholarship_allocations_amount_positive
        CHECK (allocated_amount IS NULL OR allocated_amount > 0),
    CONSTRAINT chk_scholarship_allocations_payment_status
        CHECK (
            payment_status IS NULL
            OR payment_status IN ('pending', 'processing', 'disbursed', 'failed', 'cancelled')
        )
);

CREATE INDEX IF NOT EXISTS idx_scholarship_allocations_payment_status
    ON scholarship_allocations (payment_status);

COMMENT ON TABLE scholarship_allocations IS
    'Final scholarship award and payment tracking. Enforces a one-to-one maximum relationship with applications via UNIQUE(application_id).';
