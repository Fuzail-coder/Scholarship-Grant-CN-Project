-- =============================================================================
-- Script: 01_create_database.sql (scholarship_db)
-- Purpose: Create the PostgreSQL database for the Scholarship Grant Portal.
--
-- IMPORTANT EXECUTION NOTES:
--   1. You MUST run this script while connected to a different existing database
--      (such as "postgres" or "template1"), NOT "scholarship_db".
--   2. PostgreSQL does NOT allow CREATE DATABASE inside a transaction block
--      (do NOT wrap this statement in BEGIN ... COMMIT).
--   3. gen_random_uuid() is built into PostgreSQL 13+ (including PostgreSQL 16+),
--      so no external extension is required on supported versions.
--   4. Example CLI command:
--        psql -U postgres -d postgres -f database/scholarship_db/01_create_database.sql
-- =============================================================================

CREATE DATABASE scholarship_db
    WITH
    ENCODING = 'UTF8'
    TEMPLATE = template0;

COMMENT ON DATABASE scholarship_db IS
    'Scholarship Grant Portal database storing portal accounts, profiles, financial details, scholarships, applications, document metadata, and allocations.';
