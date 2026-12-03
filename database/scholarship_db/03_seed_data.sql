-- =============================================================================
-- Script: 03_seed_data.sql (scholarship_db)
-- Purpose: Insert clearly fictional sample data for development and testing.
--
-- Execution:
--   psql -U postgres -d scholarship_db -f database/scholarship_db/03_seed_data.sql
--
-- IMPORTANT SECURITY NOTE:
--   - All CNICs, names, addresses, emails, document paths, and payment references
--     below are strictly fictional placeholders.
--   - All password_hash values are clearly marked DEVELOPMENT-ONLY PLACEHOLDERS,
--     not real credentials or production hashes. Generate real password hashes
--     with bcrypt in the backend before authentication testing.
-- =============================================================================

-- 1. Student Accounts (university_roll_no matches university_db.university_students)
INSERT INTO student_accounts (
    account_id,
    cnic,
    university_roll_no,
    password_hash,
    account_status,
    created_at,
    updated_at
)
VALUES
    (
        '11111111-1111-4111-8111-111111111101',
        '0000000000001',
        'UNI-2024-CS-001',
        'DEV_PLACEHOLDER_BCRYPT_HASH_DO_NOT_USE_STUDENT_01',
        'active',
        TIMESTAMP '2026-09-01 10:00:00',
        TIMESTAMP '2026-09-01 10:00:00'
    ),
    (
        '11111111-1111-4111-8111-111111111102',
        '0000000000002',
        'UNI-2024-CS-002',
        'DEV_PLACEHOLDER_BCRYPT_HASH_DO_NOT_USE_STUDENT_02',
        'active',
        TIMESTAMP '2026-09-02 11:30:00',
        TIMESTAMP '2026-09-02 11:30:00'
    ),
    (
        '11111111-1111-4111-8111-111111111103',
        '0000000000003',
        'UNI-2023-SE-014',
        'DEV_PLACEHOLDER_BCRYPT_HASH_DO_NOT_USE_STUDENT_03',
        'active',
        TIMESTAMP '2026-09-03 14:15:00',
        TIMESTAMP '2026-09-03 14:15:00'
    )
ON CONFLICT (account_id) DO NOTHING;

-- 2. Admin Accounts
INSERT INTO admin_accounts (
    admin_id,
    username,
    email,
    password_hash,
    is_active,
    created_at
)
VALUES
    (
        '22222222-2222-4222-8222-222222222201',
        'scholarship_admin_demo',
        'admin.demo@scholarship.example.edu',
        'DEV_PLACEHOLDER_BCRYPT_HASH_DO_NOT_USE_ADMIN_01',
        TRUE,
        TIMESTAMP '2026-08-15 09:00:00'
    ),
    (
        '22222222-2222-4222-8222-222222222202',
        'finance_reviewer_demo',
        'finance.demo@scholarship.example.edu',
        'DEV_PLACEHOLDER_BCRYPT_HASH_DO_NOT_USE_ADMIN_02',
        TRUE,
        TIMESTAMP '2026-08-20 09:30:00'
    )
ON CONFLICT (admin_id) DO NOTHING;

-- 3. Student Profiles (1:1 with student_accounts)
INSERT INTO student_profiles (
    account_id,
    domicile_district,
    domicile_province,
    permanent_address,
    current_address,
    marital_status,
    family_members
)
VALUES
    (
        '11111111-1111-4111-8111-111111111101',
        'Lahore',
        'Punjab',
        'House 10-A, Fictional Model Street, Lahore',
        'Hostel Block B, Room 12, University Campus',
        'single',
        5
    ),
    (
        '11111111-1111-4111-8111-111111111102',
        'Multan',
        'Punjab',
        'Street 4, Sample Colony, Multan',
        'House 22, Sample Town, Lahore',
        'single',
        6
    ),
    (
        '11111111-1111-4111-8111-111111111103',
        'Peshawar',
        'Khyber Pakhtunkhwa',
        'Sector C, Demo Township, Peshawar',
        'Hostel Block A, Room 05, University Campus',
        'single',
        4
    )
ON CONFLICT (account_id) DO NOTHING;

-- 4. Student Financial Info (1:1 with student_accounts)
INSERT INTO student_financial_info (
    account_id,
    monthly_family_income,
    annual_family_income,
    father_occupation,
    mother_occupation,
    earning_members,
    dependents,
    owns_house,
    other_scholarship
)
VALUES
    (
        '11111111-1111-4111-8111-111111111101',
        45000.00,
        540000.00,
        'School Teacher',
        'Homemaker',
        1,
        4,
        FALSE,
        FALSE
    ),
    (
        '11111111-1111-4111-8111-111111111102',
        62000.00,
        744000.00,
        'Small Shopkeeper',
        'Tailor',
        2,
        4,
        TRUE,
        FALSE
    ),
    (
        '11111111-1111-4111-8111-111111111103',
        38000.00,
        456000.00,
        'Retired Clerk',
        'Homemaker',
        1,
        3,
        FALSE,
        FALSE
    )
ON CONFLICT (account_id) DO NOTHING;

-- 5. Scholarships
INSERT INTO scholarships (
    scholarship_id,
    scholarship_name,
    eligibility_criteria,
    minimum_cgpa,
    maximum_family_income,
    scholarship_amount,
    application_deadline,
    available_slots,
    scholarship_status
)
VALUES
    (
        '33333333-3333-4333-8333-333333333301',
        'Merit & Need-Based Tuition Grant',
        'Enrolled full-time undergraduate student with CGPA >= 3.00 and annual family income <= 800,000 PKR.',
        3.00,
        800000.00,
        120000.00,
        DATE '2026-12-31',
        25,
        'open'
    ),
    (
        '33333333-3333-4333-8333-333333333302',
        'Computing Excellence Stipend',
        'Undergraduate student in Computing/Engineering with CGPA >= 3.25 and demonstrated financial need.',
        3.25,
        600000.00,
        85000.00,
        DATE '2026-12-20',
        10,
        'open'
    ),
    (
        '33333333-3333-4333-8333-333333333303',
        'Spring Emergency Book Allowance',
        'One-time textbook and lab fee support for low-income households.',
        2.50,
        500000.00,
        25000.00,
        DATE '2026-06-30',
        0,
        'closed'
    )
ON CONFLICT (scholarship_id) DO NOTHING;

-- 6. Applications
INSERT INTO applications (
    application_id,
    account_id,
    scholarship_id,
    application_date,
    application_status,
    admin_remarks,
    reviewed_by,
    reviewed_at
)
VALUES
    (
        '44444444-4444-4444-8444-444444444401',
        '11111111-1111-4111-8111-111111111101',
        '33333333-3333-4333-8333-333333333301',
        TIMESTAMP '2026-10-01 09:15:00',
        'approved',
        'All supporting academic and income documents verified.',
        '22222222-2222-4222-8222-222222222201',
        TIMESTAMP '2026-10-10 14:20:00'
    ),
    (
        '44444444-4444-4444-8444-444444444402',
        '11111111-1111-4111-8111-111111111102',
        '33333333-3333-4333-8333-333333333301',
        TIMESTAMP '2026-10-03 12:00:00',
        'under_review',
        'Pending final bank statement check.',
        '22222222-2222-4222-8222-222222222202',
        TIMESTAMP '2026-10-11 10:00:00'
    ),
    (
        '44444444-4444-4444-8444-444444444403',
        '11111111-1111-4111-8111-111111111103',
        '33333333-3333-4333-8333-333333333302',
        TIMESTAMP '2026-10-05 16:45:00',
        'submitted',
        NULL,
        NULL,
        NULL
    )
ON CONFLICT (application_id) DO NOTHING;

-- 7. Application Documents (metadata + secure path only; no uploaded_at column)
INSERT INTO application_documents (
    document_id,
    application_id,
    document_type,
    file_name,
    file_path,
    mime_type,
    verification_status
)
VALUES
    (
        '55555555-5555-4555-8555-555555555501',
        '44444444-4444-4444-8444-444444444401',
        'matric_certificate',
        'matric_certificate_demo01.pdf',
        '/var/lib/scholarship_portal/uploads/44444444-4444-4444-8444-444444444401/matric_certificate_demo01.pdf',
        'application/pdf',
        'verified'
    ),
    (
        '55555555-5555-4555-8555-555555555502',
        '44444444-4444-4444-8444-444444444401',
        'intermediate_certificate',
        'intermediate_certificate_demo01.pdf',
        '/var/lib/scholarship_portal/uploads/44444444-4444-4444-8444-444444444401/intermediate_certificate_demo01.pdf',
        'application/pdf',
        'verified'
    ),
    (
        '55555555-5555-4555-8555-555555555503',
        '44444444-4444-4444-8444-444444444401',
        'bank_statement',
        'bank_statement_demo01.pdf',
        '/var/lib/scholarship_portal/uploads/44444444-4444-4444-8444-444444444401/bank_statement_demo01.pdf',
        'application/pdf',
        'verified'
    ),
    (
        '55555555-5555-4555-8555-555555555504',
        '44444444-4444-4444-8444-444444444402',
        'income_certificate',
        'income_certificate_demo02.pdf',
        '/var/lib/scholarship_portal/uploads/44444444-4444-4444-8444-444444444402/income_certificate_demo02.pdf',
        'application/pdf',
        'pending'
    ),
    (
        '55555555-5555-4555-8555-555555555505',
        '44444444-4444-4444-8444-444444444403',
        'matric_certificate',
        'matric_certificate_demo03.png',
        '/var/lib/scholarship_portal/uploads/44444444-4444-4444-8444-444444444403/matric_certificate_demo03.png',
        'image/png',
        'pending'
    )
ON CONFLICT (document_id) DO NOTHING;

-- 8. Scholarship Allocations (1:1 max with applications)
INSERT INTO scholarship_allocations (
    allocation_id,
    application_id,
    allocated_amount,
    allocation_date,
    payment_status,
    payment_reference
)
VALUES
    (
        '66666666-6666-4666-8666-666666666601',
        '44444444-4444-4444-8444-444444444401',
        120000.00,
        DATE '2026-10-15',
        'disbursed',
        'DEMO-TXN-2026-0001'
    )
ON CONFLICT (allocation_id) DO NOTHING;
