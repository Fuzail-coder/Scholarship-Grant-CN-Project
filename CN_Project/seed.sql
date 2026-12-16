-- =============================================================
--  Test data: 5 students (run after schema.sql)
--
--  Test passwords
--    every student login : Test@1234
--    every admin login   : Admin@1234
--
--  Roll no = bs + degree + batch + serial, so batch 25 joined in 2025.
--  Each scholarship is either merit OR need based, so the 5
--  scholarships split into 3 merit + 2 need document records.
-- =============================================================

BEGIN;

-- 1. University students (stands in for the university API)
INSERT INTO university_students
    (roll_no, full_name, father_name, dob, gender, university_email, phone_number,
     department, degree_program, current_semester, cgpa, enrollment_year)
VALUES
    ('bscs25001', 'Ali Raza',       'Muhammad Raza',   '2006-04-12', 'Male',   'bscs25001@gmail.com', '0300-0000001', 'Computer Science',        'BS Computer Science',        3, 3.65, 2025),
    ('bsse25001', 'Fatima Noor',    'Abdul Noor',      '2006-06-30', 'Female', 'bsse25001@gmail.com', '0301-0000002', 'Software Engineering',    'BS Software Engineering',    3, 3.40, 2025),
    ('bsee24001', 'Ayesha Khan',    'Imran Khan',      '2005-09-25', 'Female', 'bsee24001@gmail.com', '0302-0000003', 'Electrical Engineering',  'BS Electrical Engineering',  5, 3.82, 2024),
    ('bsai24001', 'Hamza Siddiqui', 'Kamran Siddiqui', '2005-01-08', 'Male',   'bsai24001@gmail.com', '0303-0000004', 'Artificial Intelligence', 'BS Artificial Intelligence', 5, 2.95, 2024),
    ('bsds23001', 'Usman Tariq',    'Tariq Mehmood',   '2004-11-17', 'Male',   'bsds23001@gmail.com', '0304-0000005', 'Data Science',            'BS Data Science',            7, 3.10, 2023),
    -- Phase 2: students with no portal account yet, so signup can be shown from the frontend
    ('bscs25002', 'Zara Ahmed',     'Naveed Ahmed',    '2006-02-14', 'Female', 'bscs25002@gmail.com', '0305-0000006', 'Computer Science',        'BS Computer Science',        3, 3.55, 2025),
    ('bsse24002', 'Bilal Hassan',   'Hassan Ali',      '2005-07-03', 'Male',   'bsse24002@gmail.com', '0306-0000007', 'Software Engineering',    'BS Software Engineering',    5, 2.80, 2024),
    ('bsai25002', 'Maryam Javed',   'Javed Iqbal',     '2006-12-21', 'Female', 'bsai25002@gmail.com', '0307-0000008', 'Artificial Intelligence', 'BS Artificial Intelligence', 3, 3.90, 2025);

-- 2. Student logins (bcrypt hashes of 'Test@1234')
INSERT INTO student_login (student_email, roll_no, password_hash, created_at)
VALUES
    ('bscs25001@gmail.com', 'bscs25001', crypt('Test@1234', gen_salt('bf')), '2026-11-01 10:15:00'),
    ('bsse25001@gmail.com', 'bsse25001', crypt('Test@1234', gen_salt('bf')), '2026-11-02 14:40:00'),
    ('bsee24001@gmail.com', 'bsee24001', crypt('Test@1234', gen_salt('bf')), '2026-11-03 09:05:00'),
    ('bsai24001@gmail.com', 'bsai24001', crypt('Test@1234', gen_salt('bf')), '2026-11-04 16:20:00'),
    ('bsds23001@gmail.com', 'bsds23001', crypt('Test@1234', gen_salt('bf')), '2026-11-05 11:30:00'),
    -- Phase 2: accounts that have NOT applied yet, to test the apply form and uploads
    ('bscs25002@gmail.com', 'bscs25002', crypt('Test@1234', gen_salt('bf')), '2026-12-01 10:00:00'),
    ('bsse24002@gmail.com', 'bsse24002', crypt('Test@1234', gen_salt('bf')), '2026-12-01 10:05:00');
    -- bsai25002 is left without an account so the signup page can be tested later

-- 3. Admin logins (bcrypt hashes of 'Admin@1234')
INSERT INTO admin_login (admin_email, password_hash)
VALUES
    ('ahmed@gmail.com', crypt('Admin@1234', gen_salt('bf'))),
    ('sara@gmail.com',  crypt('Admin@1234', gen_salt('bf'))),
    ('bilal@gmail.com', crypt('Admin@1234', gen_salt('bf'))),
    ('hina@gmail.com',  crypt('Admin@1234', gen_salt('bf'))),
    ('zain@gmail.com',  crypt('Admin@1234', gen_salt('bf')));

-- 4. Scholarships
INSERT INTO scholarships
    (scholarship_id, roll_no, full_name, father_name, dob, gender, university_email, phone_number,
     department, degree_program, current_semester, cgpa, enrollment_year, address, scholarship_type)
VALUES
    ('SCH-001', 'bscs25001', 'Ali Raza',       'Muhammad Raza',   '2006-04-12', 'Male',   'bscs25001@gmail.com', '0300-0000001', 'Computer Science',        'BS Computer Science',        3, 3.65, 2025, 'House 12, Street 4, Gulshan-e-Iqbal, Karachi',  'merit_based'),
    ('SCH-002', 'bsse25001', 'Fatima Noor',    'Abdul Noor',      '2006-06-30', 'Female', 'bsse25001@gmail.com', '0301-0000002', 'Software Engineering',    'BS Software Engineering',    3, 3.40, 2025, 'House 3, Street 9, Model Town, Lahore',         'merit_based'),
    ('SCH-003', 'bsee24001', 'Ayesha Khan',    'Imran Khan',      '2005-09-25', 'Female', 'bsee24001@gmail.com', '0302-0000003', 'Electrical Engineering',  'BS Electrical Engineering',  5, 3.82, 2024, 'Flat 5-B, Block 13, North Nazimabad, Karachi',  'merit_based'),
    ('SCH-004', 'bsai24001', 'Hamza Siddiqui', 'Kamran Siddiqui', '2005-01-08', 'Male',   'bsai24001@gmail.com', '0303-0000004', 'Artificial Intelligence', 'BS Artificial Intelligence', 5, 2.95, 2024, 'House 88, Sector 11-C, New Karachi, Karachi',   'need_based'),
    ('SCH-005', 'bsds23001', 'Usman Tariq',    'Tariq Mehmood',   '2004-11-17', 'Male',   'bsds23001@gmail.com', '0304-0000005', 'Data Science',            'BS Data Science',            7, 3.10, 2023, 'Village Chak 45, Tehsil Jaranwala, Faisalabad', 'need_based');

-- Phase 2: monthly family income (PKR) for the need based applicants
UPDATE scholarships SET family_income = 45000 WHERE scholarship_id = 'SCH-004';
UPDATE scholarships SET family_income = 30000 WHERE scholarship_id = 'SCH-005';

-- 5. Applications (one per scholarship). Before the deadline every request is
--    'pending' (shown as Submitted); results are worked out at the deadline.
INSERT INTO application (application_id, scholarship_id, status, submitted_at)
VALUES
    ('APP-001', 'SCH-001', 'pending',      '2026-11-10 12:00:00'),
    ('APP-002', 'SCH-002', 'pending',      '2026-11-11 15:30:00'),
    ('APP-003', 'SCH-003', 'pending',      '2026-11-12 10:45:00'),
    ('APP-004', 'SCH-004', 'pending',      '2026-11-13 09:20:00'),
    ('APP-005', 'SCH-005', 'pending',      '2026-11-14 17:10:00');

-- 6. Merit-based documents (SCH-001, SCH-002, SCH-003)
INSERT INTO merit_based_scholarship
    (merit_based_id, scholarship_id, id_file_path, transcript_file_path,
     domicile_image_file_path, photo_file_path, intermediate_result_file_path)
VALUES
    ('MER-001', 'SCH-001', 'uploads/bscs25001/id_card.pdf', 'uploads/bscs25001/transcript.pdf',
     'uploads/bscs25001/domicile.jpg', 'uploads/bscs25001/photo.jpg', 'uploads/bscs25001/intermediate_result.pdf'),
    ('MER-002', 'SCH-002', 'uploads/bsse25001/id_card.pdf', 'uploads/bsse25001/transcript.pdf',
     'uploads/bsse25001/domicile.jpg', 'uploads/bsse25001/photo.jpg', 'uploads/bsse25001/intermediate_result.pdf'),
    ('MER-003', 'SCH-003', 'uploads/bsee24001/id_card.pdf', 'uploads/bsee24001/transcript.pdf',
     'uploads/bsee24001/domicile.jpg', 'uploads/bsee24001/photo.jpg', 'uploads/bsee24001/intermediate_result.pdf');

-- 7. Need-based documents (SCH-004, SCH-005)
INSERT INTO need_based_scholarship
    (need_based_id, scholarship_id, id_file_path, financial_assistance_file_path,
     domicile_image_file_path, transcript_file_path, bank_statement_file_path, photo_file_path)
VALUES
    ('NED-001', 'SCH-004', 'uploads/bsai24001/id_card.pdf', 'uploads/bsai24001/financial_assistance_form.pdf',
     'uploads/bsai24001/domicile.jpg', 'uploads/bsai24001/transcript.pdf',
     'uploads/bsai24001/bank_statement.pdf', 'uploads/bsai24001/photo.jpg'),
    ('NED-002', 'SCH-005', 'uploads/bsds23001/id_card.pdf', 'uploads/bsds23001/financial_assistance_form.pdf',
     'uploads/bsds23001/domicile.jpg', 'uploads/bsds23001/transcript.pdf',
     'uploads/bsds23001/bank_statement.pdf', 'uploads/bsds23001/photo.jpg');

-- 8. Portal settings: deadline (Pakistan time) and number of scholarships
INSERT INTO portal_settings (id, application_deadline, merit_seats, need_seats)
VALUES (1, '2027-01-31 23:59:59+05', 2, 1);

-- Move the ID counters past the test rows, so the app's next
-- inserts get SCH-006, APP-006, MER-004 and NED-003.
SELECT setval('scholarship_seq', 5);
SELECT setval('application_seq', 5);
SELECT setval('merit_seq',       3);
SELECT setval('need_seq',        2);

COMMIT;
