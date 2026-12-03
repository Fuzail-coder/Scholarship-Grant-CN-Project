# Scholarship Grant Portal — Database Documentation

## 1. Purpose of This Directory

The `database/` directory contains the complete PostgreSQL database design, schema definitions, constraints, indexes, documentation, and fictional development seed data for the **University Scholarship Grant Portal**.

It is organized into two separate database script directories (`university_db/` and `scholarship_db/`) and a `design/` directory holding the requirements, data dictionary, and ER diagram.

---

## 2. Database Architecture Overview

The system uses **two separate PostgreSQL databases** to maintain clean separation between official university records and portal-managed scholarship data:

1. **`university_db` (Official University Records)**
   - Represents the university's existing authoritative student registry.
   - Read by the portal backend during student registration to verify that a student exists and to autofill official university details (such as full name, father's name, department, degree program, and enrollment year).

2. **`scholarship_db` (Scholarship Grant Portal)**
   - Belongs exclusively to the Scholarship Grant Portal application.
   - Stores student portal login accounts, administrator accounts, student domicile/address profiles, family financial details, scholarship programs, applications, uploaded document metadata, and final scholarship allocations.

---

## 3. Summary of All Nine Tables

### `university_db` (1 Table)
| # | Table | Purpose |
|---|---|---|
| 1 | `university_students` | Stores official university student records keyed by `student_id` and uniquely identified by `university_roll_no`. |

### `scholarship_db` (8 Tables)
| # | Table | Purpose |
|---|---|---|
| 2 | `student_accounts` | Stores student portal login accounts (`cnic`, `university_roll_no`, `password_hash`, `account_status`). |
| 3 | `admin_accounts` | Stores administrator login accounts (`username`, `email`, `password_hash`, `is_active`). |
| 4 | `student_profiles` | Stores 1:1 personal, domicile, and address information extending `student_accounts`. |
| 5 | `student_financial_info` | Stores 1:1 family income, occupation, and household financial data extending `student_accounts`. |
| 6 | `scholarships` | Stores scholarship opportunities, eligibility thresholds, amounts, deadlines, and available slots. |
| 7 | `applications` | Stores student scholarship applications, status transitions, and optional admin review metadata. |
| 8 | `application_documents` | Stores metadata and secure file paths for supporting documents (matric/intermediate certificates, bank statements, etc.). |
| 9 | `scholarship_allocations` | Stores final scholarship award amounts and payment disbursement status (at most one allocation per application). |

---

## 4. How the Two Databases Communicate Conceptually

PostgreSQL **does not support standard foreign key constraints across separate databases**. Instead, the boundary is enforced cleanly at the backend application layer:

1. A student submits their **university roll number**, **CNIC**, and **password** on the registration form.
2. The backend queries **`university_db.university_students`** using `university_roll_no` to confirm the student record exists (and is eligible/active).
3. Official attributes (`full_name`, `father_name`, `date_of_birth`, `department`, `degree_program`, `current_semester`, etc.) are retrieved from `university_db` and autofilled without duplicating them unnecessarily into `scholarship_db`.
4. The backend creates the portal account in **`scholarship_db.student_accounts`**, storing the verified `university_roll_no` alongside the student's `cnic` and `bcrypt` `password_hash`.

For deeper architectural details, see:
- [Design Requirements](design/requirements.md)
- [Data Dictionary](design/data_dictionary.md)
- [ER Diagram](design/er_diagram.md)

---

## 5. SQL Execution Order

Run the scripts in the exact numerical order within each database folder:

1. **University Database (`university_db`)**:
   1. `database/university_db/01_create_database.sql` *(run while connected to `postgres`, NOT inside a transaction)*
   2. `database/university_db/02_create_tables.sql` *(run while connected to `university_db`)*
   3. `database/university_db/03_seed_data.sql` *(run while connected to `university_db`)*

2. **Scholarship Database (`scholarship_db`)**:
   1. `database/scholarship_db/01_create_database.sql` *(run while connected to `postgres`, NOT inside a transaction)*
   2. `database/scholarship_db/02_create_tables.sql` *(run while connected to `scholarship_db`)*
   3. `database/scholarship_db/03_seed_data.sql` *(run while connected to `scholarship_db`)*

---

## 6. Example PostgreSQL Commands

```bash
# 1. Create both databases from the default 'postgres' database
psql -U postgres -d postgres -f database/university_db/01_create_database.sql
psql -U postgres -d postgres -f database/scholarship_db/01_create_database.sql

# 2. Create tables and indexes in each database
psql -U postgres -d university_db -f database/university_db/02_create_tables.sql
psql -U postgres -d scholarship_db -f database/scholarship_db/02_create_tables.sql

# 3. Load fictional development seed data
psql -U postgres -d university_db -f database/university_db/03_seed_data.sql
psql -U postgres -d scholarship_db -f database/scholarship_db/03_seed_data.sql
```

---

## 7. Prerequisites & Assumptions

- **PostgreSQL 13+** (recommended: **PostgreSQL 16** per the project tech stack). `gen_random_uuid()` is built into PostgreSQL 13+ core, so no external UUID extension is needed.
- **No Plain-Text Passwords**: `03_seed_data.sql` uses clearly labeled placeholder strings for `password_hash`; the backend must hash real passwords using `bcrypt` before inserting or verifying credentials.
- **Document Storage**: `application_documents` stores metadata and secure filesystem paths only; actual files (PDFs/images) live on protected server storage outside PostgreSQL.
- **Local Binding**: In deployment/Phase 1, PostgreSQL listens only on `127.0.0.1:5432` and is accessed exclusively by the backend service.
