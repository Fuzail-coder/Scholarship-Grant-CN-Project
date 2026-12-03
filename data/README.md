# Mock Dataset (`data/`)

This directory contains large, clearly fictional mock datasets for development, load testing, pagination, and filtering across both `university_db` and `scholarship_db`.

## Files & Record Counts

| File | Target Database | Tables & Counts |
|---|---|---|
| `university_db_mock.sql` | `university_db` | `university_students` (200 records: `UNI-MOCK-0001` – `UNI-MOCK-0200`) |
| `scholarship_db_mock.sql` | `scholarship_db` | `student_accounts` (160), `admin_accounts` (5), `student_profiles` (160), `student_financial_info` (160), `scholarships` (6), `applications` (220), `application_documents` (440), `scholarship_allocations` (58) |

> [!NOTE]
> - Only 160 of the 200 university students have registered portal accounts in `student_accounts`, leaving 40 unregistered university students (`UNI-MOCK-0161` – `UNI-MOCK-0200`) for testing registration and roll-number verification.
> - All CNICs (`9000000000001` – `9000000000160`), names, emails, file paths, payment references, and `password_hash` placeholders are strictly fictional.

## Loading the Mock Data

Ensure the databases and tables have already been created using the scripts in `database/university_db/` and `database/scholarship_db/`, then run:

```bash
psql -U postgres -d university_db -f data/university_db_mock.sql
psql -U postgres -d scholarship_db -f data/scholarship_db_mock.sql
```
