-- Database: student_management   (SQLite; file: database/student_management.db)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS courses (
    course_name TEXT PRIMARY KEY CHECK (length(trim(course_name)) > 0)
);

CREATE TABLE IF NOT EXISTS students (
    student_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name              TEXT NOT NULL
                      CHECK (length(trim(name)) BETWEEN 2 AND 100),
    email             TEXT NOT NULL UNIQUE COLLATE NOCASE
                      CHECK (email LIKE '%_@_%._%' AND email NOT LIKE '% %' AND length(email) <= 254),
    phone             TEXT NOT NULL
                      CHECK (length(replace(phone, '+', '')) BETWEEN 10 AND 15
                             AND substr(phone, 1, 1) GLOB '[0-9+]'
                             AND substr(phone, 2) NOT GLOB '*[^0-9]*'),
    course            TEXT NOT NULL
                      REFERENCES courses (course_name) ON UPDATE CASCADE ON DELETE RESTRICT,
    registration_date TEXT NOT NULL DEFAULT (date('now', 'localtime'))
                      CHECK (date(registration_date, '+0 days') IS registration_date)
);

CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('admin', 'viewer'))
);

CREATE INDEX IF NOT EXISTS idx_students_name ON students (name);

INSERT OR IGNORE INTO courses (course_name) VALUES
    ('B.Tech Computer Science'),
    ('B.Tech Information Technology'),
    ('BCA'),
    ('MCA'),
    ('BBA'),
    ('MBA');
