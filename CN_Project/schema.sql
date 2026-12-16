-- =============================================================
--  Scholarship Management System - PostgreSQL schema (new ERD)
--  Run this first, then seed.sql
--
--  Formats used
--    roll_no          : bs + degree + batch + serial   e.g. bscs25001
--    university_email : <roll_no>@gmail.com            e.g. bscs25001@gmail.com
--    admin_email      : <name>@gmail.com               e.g. ahmed@gmail.com
--    short IDs        : SCH-001, APP-001, MER-001, NED-001 (made automatically)
-- =============================================================

-- pgcrypto: crypt()/gen_salt() used in seed.sql to hash test passwords
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Drop old versions (children first) so this script can be re-run.
-- WARNING: this deletes any data already in these tables.
DROP TABLE IF EXISTS portal_settings         CASCADE;
DROP TABLE IF EXISTS chatbot_faq             CASCADE;
DROP TABLE IF EXISTS application             CASCADE;
DROP TABLE IF EXISTS merit_based_scholarship CASCADE;
DROP TABLE IF EXISTS need_based_scholarship  CASCADE;
DROP TABLE IF EXISTS scholarships            CASCADE;
DROP TABLE IF EXISTS student_login           CASCADE;
DROP TABLE IF EXISTS university_students     CASCADE;
DROP TABLE IF EXISTS admin_login             CASCADE;

DROP SEQUENCE IF EXISTS scholarship_seq, application_seq, merit_seq, need_seq;


-- -------------------------------------------------------------
-- Short ID generator: next_short_id('SCH', 'scholarship_seq') -> 'SCH-001'
-- Pads to 3 digits; after 999 it simply grows (SCH-1000).
-- -------------------------------------------------------------
CREATE SEQUENCE scholarship_seq;
CREATE SEQUENCE application_seq;
CREATE SEQUENCE merit_seq;
CREATE SEQUENCE need_seq;

CREATE OR REPLACE FUNCTION next_short_id(prefix TEXT, seq_name TEXT)
RETURNS TEXT AS $$
DECLARE
    n BIGINT := nextval(seq_name);
BEGIN
    RETURN prefix || '-' || LPAD(n::TEXT, GREATEST(3, LENGTH(n::TEXT)), '0');
END;
$$ LANGUAGE plpgsql;


-- -------------------------------------------------------------
-- 1. UNIVERSITY_STUDENTS
--    The university's own student records. In the real system this
--    data comes from the university API; here it is a local table
--    so the project can be tested.
-- -------------------------------------------------------------
CREATE TABLE university_students (
    roll_no           VARCHAR(20)   PRIMARY KEY,               -- e.g. bscs25001
    full_name         VARCHAR(100)  NOT NULL,
    father_name       VARCHAR(100)  NOT NULL,
    dob               DATE          NOT NULL,
    gender            VARCHAR(10)   NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    university_email  VARCHAR(150)  NOT NULL UNIQUE,           -- e.g. bscs25001@gmail.com
    phone_number      TEXT,
    department        VARCHAR(100)  NOT NULL,
    degree_program    VARCHAR(100)  NOT NULL,
    current_semester  SMALLINT      CHECK (current_semester BETWEEN 1 AND 12),
    cgpa              NUMERIC(3,2)  CHECK (cgpa BETWEEN 0 AND 4),
    enrollment_year   SMALLINT      CHECK (enrollment_year BETWEEN 1990 AND 2100)
);


-- -------------------------------------------------------------
-- 2. STUDENT_LOGIN
--    Student accounts on the portal. The email is verified against
--    the university API (dashed line in the ERD), so there is no
--    foreign key to university_students.
-- -------------------------------------------------------------
CREATE TABLE student_login (
    student_email  VARCHAR(150)  PRIMARY KEY,                  -- e.g. bscs25001@gmail.com
    roll_no        VARCHAR(20)   NOT NULL UNIQUE,              -- e.g. bscs25001
    password_hash  VARCHAR(255)  NOT NULL,
    created_at     TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- -------------------------------------------------------------
-- 3. ADMIN_LOGIN
-- -------------------------------------------------------------
CREATE TABLE admin_login (
    admin_email    VARCHAR(150)  PRIMARY KEY,                  -- e.g. ahmed@gmail.com
    password_hash  VARCHAR(255)  NOT NULL
);


-- -------------------------------------------------------------
-- 4. SCHOLARSHIPS
--    The scholarship form. Student details are copied in from the
--    university API, plus the address and the scholarship type.
--    ERD: one student login owns zero or one scholarship, hence
--    UNIQUE on roll_no. Remove UNIQUE if a student may apply more
--    than once.
-- -------------------------------------------------------------
CREATE TABLE scholarships (
    scholarship_id    VARCHAR(15)   PRIMARY KEY DEFAULT next_short_id('SCH', 'scholarship_seq'),
    roll_no           VARCHAR(20)   NOT NULL UNIQUE
                                    REFERENCES student_login (roll_no)
                                    ON UPDATE CASCADE ON DELETE CASCADE,
    full_name         VARCHAR(100)  NOT NULL,
    father_name       VARCHAR(100)  NOT NULL,
    dob               DATE          NOT NULL,
    gender            VARCHAR(10)   NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    university_email  VARCHAR(150)  NOT NULL,
    phone_number      TEXT,
    department        VARCHAR(100)  NOT NULL,
    degree_program    VARCHAR(100)  NOT NULL,
    current_semester  SMALLINT      CHECK (current_semester BETWEEN 1 AND 12),
    cgpa              NUMERIC(3,2)  CHECK (cgpa BETWEEN 0 AND 4),
    enrollment_year   SMALLINT      CHECK (enrollment_year BETWEEN 1990 AND 2100),
    address           TEXT          NOT NULL,
    scholarship_type  VARCHAR(20)   NOT NULL
                                    CHECK (scholarship_type IN ('merit_based', 'need_based')),
    family_income     INTEGER       CHECK (family_income >= 0)   -- monthly PKR, need based only
);


-- -------------------------------------------------------------
-- 5. APPLICATION
--    ERD: a scholarship submits zero or one application.
-- -------------------------------------------------------------
CREATE TABLE application (
    application_id  VARCHAR(15)  PRIMARY KEY DEFAULT next_short_id('APP', 'application_seq'),
    scholarship_id  VARCHAR(15)  NOT NULL UNIQUE
                                 REFERENCES scholarships (scholarship_id) ON DELETE CASCADE,
    status          VARCHAR(20)  NOT NULL DEFAULT 'pending'
                                 CHECK (status IN ('pending', 'under_review', 'approved', 'rejected', 'cancelled')),
    submitted_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- -------------------------------------------------------------
-- 6. MERIT_BASED_SCHOLARSHIP  (documents for merit scholarships)
--    ERD: a scholarship has zero or one merit record.
--    Phase 2: a path is NULL when an admin discarded that file; the
--    student then uploads only that document again.
-- -------------------------------------------------------------
CREATE TABLE merit_based_scholarship (
    merit_based_id                 VARCHAR(15)  PRIMARY KEY DEFAULT next_short_id('MER', 'merit_seq'),
    scholarship_id                 VARCHAR(15)  NOT NULL UNIQUE
                                                REFERENCES scholarships (scholarship_id) ON DELETE CASCADE,
    id_file_path                   TEXT,
    transcript_file_path           TEXT,
    domicile_image_file_path       TEXT,
    photo_file_path                TEXT,
    intermediate_result_file_path  TEXT
);


-- -------------------------------------------------------------
-- 7. NEED_BASED_SCHOLARSHIP  (documents for need scholarships)
--    ERD: a scholarship has zero or one need record.
-- -------------------------------------------------------------
CREATE TABLE need_based_scholarship (
    need_based_id                   VARCHAR(15)  PRIMARY KEY DEFAULT next_short_id('NED', 'need_seq'),
    scholarship_id                  VARCHAR(15)  NOT NULL UNIQUE
                                                 REFERENCES scholarships (scholarship_id) ON DELETE CASCADE,
    id_file_path                    TEXT,
    financial_assistance_file_path  TEXT,
    domicile_image_file_path        TEXT,
    transcript_file_path            TEXT,
    bank_statement_file_path        TEXT,
    photo_file_path                 TEXT
);


-- -------------------------------------------------------------
-- 8. CHATBOT_FAQ  (Phase 2)
--    Questions and answers that admins add from the dashboard.
--    The chatbot uses them together with the built-in app/faq.json.
--    questions: one example question per line.
-- -------------------------------------------------------------
CREATE TABLE chatbot_faq (
    faq_id      SERIAL        PRIMARY KEY,
    answer      TEXT          NOT NULL,
    questions   TEXT          NOT NULL,
    created_by  VARCHAR(150)  NOT NULL,
    updated_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- -------------------------------------------------------------
-- 9. PORTAL_SETTINGS  (Phase 2, exactly one row, id = 1)
--    Set by admins on the dashboard. When the deadline passes the
--    backend ranks the requests (merit: CGPA, need: family income),
--    approves the top merit_seats / need_seats and rejects the rest,
--    then fills in results_published_at.
-- -------------------------------------------------------------
CREATE TABLE portal_settings (
    id                    SMALLINT     PRIMARY KEY CHECK (id = 1),
    application_deadline  TIMESTAMPTZ  NOT NULL,
    merit_seats           INTEGER      NOT NULL CHECK (merit_seats >= 0),
    need_seats            INTEGER      NOT NULL CHECK (need_seats >= 0),
    results_published_at  TIMESTAMPTZ
);
