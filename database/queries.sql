-- Run with:  sqlite3 database/student_management.db < database/queries.sql
PRAGMA foreign_keys = ON;
.headers on
.mode column

-- INSERT
INSERT INTO students (name, email, phone, course, registration_date)
VALUES ('Neha Verma', 'neha.verma@example.com', '9876500010', 'BCA', '2026-12-01');

-- SELECT: all students
SELECT * FROM students ORDER BY student_id;

-- SELECT: one student by ID
SELECT * FROM students WHERE student_id = 1;

-- SELECT: search by name (partial, case-insensitive) or ID
SELECT * FROM students WHERE name LIKE '%neha%' OR student_id = 1;

-- SELECT: relationship (JOIN) - number of students per course, including empty courses
SELECT c.course_name, COUNT(s.student_id) AS total_students
FROM courses c LEFT JOIN students s ON s.course = c.course_name
GROUP BY c.course_name ORDER BY total_students DESC, c.course_name;

-- UPDATE
UPDATE students SET phone = '9876599999', course = 'MCA'
WHERE email = 'neha.verma@example.com';

-- DELETE
DELETE FROM students WHERE email = 'neha.verma@example.com';

-- CONSTRAINT CHECKS (each of these must FAIL; uncomment one at a time)
-- Duplicate email:
-- INSERT INTO students (name,email,phone,course) VALUES ('Copy','aarav.sharma@example.com','9876500099','BCA');
-- Missing name:
-- INSERT INTO students (email,phone,course) VALUES ('x@example.com','9876500099','BCA');
-- Invalid phone:
-- INSERT INTO students (name,email,phone,course) VALUES ('Bad Phone','bp@example.com','12ab','BCA');
-- Unknown course (foreign key):
-- INSERT INTO students (name,email,phone,course) VALUES ('Bad Course','bc@example.com','9876500099','XYZ');
