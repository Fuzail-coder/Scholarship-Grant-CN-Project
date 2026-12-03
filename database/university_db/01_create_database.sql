-- =============================================================================
-- Script: 01_create_database.sql (university_db)
-- Purpose: Create the PostgreSQL database for official university student records.
--
-- IMPORTANT EXECUTION NOTES:
--   1. You MUST run this script while connected to a different existing database
--      (such as "postgres" or "template1"), NOT "university_db".
--   2. PostgreSQL does NOT allow CREATE DATABASE inside a transaction block
--      (do NOT wrap this statement in BEGIN ... COMMIT).
--   3. Example CLI command:
--        psql -U postgres -d postgres -f database/university_db/01_create_database.sql
-- =============================================================================

CREATE DATABASE university_db
    WITH
    ENCODING = 'UTF8'
    TEMPLATE = template0;

COMMENT ON DATABASE university_db IS
    'Official university student records database used as the source of truth for roll number verification.';
