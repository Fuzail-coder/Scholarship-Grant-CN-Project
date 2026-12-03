-- =============================================================================
-- Script: 03_seed_data.sql (university_db)
-- Purpose: Insert clearly fictional university student records for development.
--
-- Execution:
--   psql -U postgres -d university_db -f database/university_db/03_seed_data.sql
--
-- Note:
--   All names, emails, phone numbers, and roll numbers below are fictional.
--   No CNICs or real personal records are stored here.
-- =============================================================================

INSERT INTO university_students (
    university_roll_no,
    full_name,
    father_name,
    date_of_birth,
    gender,
    university_email,
    phone_number,
    department,
    degree_program,
    current_semester,
    enrollment_year,
    academic_status
)
VALUES
    (
        'UNI-2024-CS-001',
        'Amina Tariq Demo',
        'Tariq Mahmood Demo',
        DATE '2005-03-14',
        'Female',
        'amina.demo01@university.example.edu',
        '+92-300-0000101',
        'Computer Science',
        'BS Computer Science',
        5,
        2024,
        'active'
    ),
    (
        'UNI-2024-CS-002',
        'Bilal Ahmed Demo',
        'Ahmed Raza Demo',
        DATE '2004-11-22',
        'Male',
        'bilal.demo02@university.example.edu',
        '+92-300-0000102',
        'Computer Science',
        'BS Computer Science',
        5,
        2024,
        'active'
    ),
    (
        'UNI-2023-SE-014',
        'Sara Khan Demo',
        'Imran Khan Demo',
        DATE '2004-06-08',
        'Female',
        'sara.demo14@university.example.edu',
        '+92-300-0000103',
        'Software Engineering',
        'BS Software Engineering',
        7,
        2023,
        'active'
    ),
    (
        'UNI-2025-EE-009',
        'Hamza Farooq Demo',
        'Farooq Ali Demo',
        DATE '2006-01-19',
        'Male',
        'hamza.demo09@university.example.edu',
        '+92-300-0000104',
        'Electrical Engineering',
        'BS Electrical Engineering',
        3,
        2025,
        'active'
    ),
    (
        'UNI-2021-CS-045',
        'Zainab Nadeem Demo',
        'Nadeem Akhtar Demo',
        DATE '2002-09-30',
        'Female',
        'zainab.demo45@university.example.edu',
        '+92-300-0000105',
        'Computer Science',
        'BS Computer Science',
        8,
        2021,
        'graduated'
    ),
    (
        'UNI-2023-AI-021',
        'Usman Siddiqui Demo',
        'Khalid Siddiqui Demo',
        DATE '2004-04-12',
        'Male',
        'usman.demo21@university.example.edu',
        '+92-300-0000106',
        'Artificial Intelligence',
        'BS Artificial Intelligence',
        6,
        2023,
        'on_leave'
    )
ON CONFLICT (university_roll_no) DO NOTHING;
