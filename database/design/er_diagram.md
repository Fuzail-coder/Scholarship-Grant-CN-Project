# Entity-Relationship Diagram

The Scholarship Grant Portal spans **two separate PostgreSQL databases**:

1. **Logical Section A — `university_db`**: Official university student registry (`university_students`).
2. **Logical Section B — `scholarship_db`**: Scholarship portal accounts, profiles, financial details, scholarships, applications, document metadata, and allocations.

> [!IMPORTANT]
> PostgreSQL does not support foreign keys across separate databases. In the diagram below, the dashed relationship between `university_students` (`university_db`) and `student_accounts` (`scholarship_db`) represents **application-level matching via `university_roll_no`**, **NOT** a PostgreSQL foreign key constraint.

## Complete System ER Diagram (All 9 Tables)

```mermaid
erDiagram
    %% =========================================================
    %% LOGICAL SECTION A: university_db (Official University DB)
    %% =========================================================
    university_students {
        BIGINT student_id PK "Identity primary key"
        VARCHAR(30) university_roll_no UK "Not null; cross-DB match key"
        VARCHAR(150) full_name "Not null"
        VARCHAR(150) father_name "Not null"
        DATE date_of_birth "Not null"
        VARCHAR(20) gender "Nullable"
        VARCHAR(150) university_email "Nullable"
        VARCHAR(20) phone_number "Nullable"
        VARCHAR(100) department "Nullable"
        VARCHAR(100) degree_program "Nullable"
        SMALLINT current_semester "Nullable"
        SMALLINT enrollment_year "Nullable"
        VARCHAR(30) academic_status "Default 'active'"
    }

    %% =========================================================
    %% LOGICAL SECTION B: scholarship_db (Portal Database)
    %% =========================================================
    student_accounts {
        UUID account_id PK "Default gen_random_uuid()"
        VARCHAR(13) cnic UK "Not null; 13 digits"
        VARCHAR(30) university_roll_no UK "Not null; matched to university_db"
        VARCHAR(255) password_hash "Not null; bcrypt"
        VARCHAR(20) account_status "Not null; default 'active'"
        TIMESTAMP created_at "Not null"
        TIMESTAMP updated_at "Not null"
    }

    admin_accounts {
        UUID admin_id PK "Default gen_random_uuid()"
        VARCHAR(50) username UK "Not null"
        VARCHAR(150) email UK "Not null"
        VARCHAR(255) password_hash "Not null; bcrypt"
        BOOLEAN is_active "Not null; default TRUE"
        TIMESTAMP created_at "Not null"
    }

    student_profiles {
        UUID account_id PK,FK "References student_accounts"
        VARCHAR(100) domicile_district "Nullable"
        VARCHAR(100) domicile_province "Nullable"
        TEXT permanent_address "Nullable"
        TEXT current_address "Nullable"
        VARCHAR(20) marital_status "Nullable"
        INTEGER family_members "Nullable"
    }

    student_financial_info {
        UUID account_id PK,FK "References student_accounts"
        NUMERIC(12,2) monthly_family_income "Nullable; >= 0"
        NUMERIC(12,2) annual_family_income "Nullable; >= 0"
        VARCHAR(100) father_occupation "Nullable"
        VARCHAR(100) mother_occupation "Nullable"
        INTEGER earning_members "Nullable; >= 0"
        INTEGER dependents "Nullable; >= 0"
        BOOLEAN owns_house "Nullable"
        BOOLEAN other_scholarship "Nullable"
    }

    scholarships {
        UUID scholarship_id PK "Default gen_random_uuid()"
        VARCHAR(150) scholarship_name "Not null"
        TEXT eligibility_criteria "Nullable"
        NUMERIC(3,2) minimum_cgpa "Nullable; 0.00-4.00"
        NUMERIC(12,2) maximum_family_income "Nullable; >= 0"
        NUMERIC(12,2) scholarship_amount "Nullable; > 0"
        DATE application_deadline "Nullable"
        INTEGER available_slots "Nullable; >= 0"
        VARCHAR(20) scholarship_status "Not null; default 'open'"
    }

    applications {
        UUID application_id PK "Default gen_random_uuid()"
        UUID account_id FK "Not null; unique with scholarship_id"
        UUID scholarship_id FK "Not null; unique with account_id"
        TIMESTAMP application_date "Not null"
        VARCHAR(30) application_status "Not null; default 'submitted'"
        TEXT admin_remarks "Nullable"
        UUID reviewed_by FK "Nullable; references admin_accounts"
        TIMESTAMP reviewed_at "Nullable"
    }

    application_documents {
        UUID document_id PK "Default gen_random_uuid()"
        UUID application_id FK "Not null; references applications"
        VARCHAR(50) document_type "Not null"
        VARCHAR(255) file_name "Not null"
        TEXT file_path "Not null"
        VARCHAR(100) mime_type "Nullable"
        VARCHAR(30) verification_status "Not null; default 'pending'"
    }

    scholarship_allocations {
        UUID allocation_id PK "Default gen_random_uuid()"
        UUID application_id UK,FK "Not null; unique 1:1 with applications"
        NUMERIC(12,2) allocated_amount "Nullable; > 0"
        DATE allocation_date "Default CURRENT_DATE"
        VARCHAR(30) payment_status "Default 'pending'"
        VARCHAR(100) payment_reference "Nullable"
    }

    %% Cross-database logical relationship (Application-level only; NO PostgreSQL FK)
    university_students ||..o| student_accounts : "application-level match via university_roll_no (not a DB FK)"

    %% Intra-database foreign key relationships within scholarship_db
    student_accounts ||--o| student_profiles : "has 1:1 profile"
    student_accounts ||--o| student_financial_info : "has 1:1 financial info"
    student_accounts ||--o{ applications : "submits"
    scholarships ||--o{ applications : "receives"
    admin_accounts ||--o{ applications : "reviews (optional)"
    applications ||--o{ application_documents : "has document metadata"
    applications ||--o| scholarship_allocations : "awarded at most one"
```
