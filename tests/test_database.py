"""Database tests: CRUD and constraints, straight against SQL (no API)."""
import sqlite3

import pytest

INSERT = "INSERT INTO students (name, email, phone, course, registration_date) VALUES (?, ?, ?, ?, ?)"
GOOD = ("Neha Verma", "neha@example.com", "9876500010", "BCA", "2026-12-01")


def outcome(db, sql, params=()):
    try:
        db.execute(sql, params)
        return "accepted"
    except sqlite3.IntegrityError as exc:
        return f"rejected ({str(exc).split(' constraint')[0]})"


def test_crud(db, record):
    db.execute(INSERT, GOOD)
    count = lambda: db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    record("database", "DB-01", "INSERT a student", "1 row", f"{count()} row")
    name = db.execute("SELECT name FROM students WHERE student_id = 1").fetchone()[0]
    record("database", "DB-02", "SELECT by primary key", "Neha Verma", name)
    changed = db.execute("UPDATE students SET course = 'MCA' WHERE student_id = 1").rowcount
    record("database", "DB-03", "UPDATE course", "1 row changed", f"{changed} row changed")
    db.execute("DELETE FROM students WHERE student_id = 1")
    record("database", "DB-04", "DELETE the student", "0 rows", f"{count()} rows")
    db.execute(INSERT, GOOD)
    new_id = db.execute("SELECT student_id FROM students").fetchone()[0]
    record("database", "DB-05", "Deleted ID is not reused", "ID 2", f"ID {new_id}")


def replace(index, value):
    row = list(GOOD)
    row[0:2] = ["Other Person", "other@example.com"]
    row[index] = value
    return tuple(row)


CASES = [
    ("DB-06", "Duplicate email", replace(1, "neha@example.com"), "UNIQUE"),
    ("DB-07", "Duplicate email, different case", replace(1, "NEHA@EXAMPLE.COM"), "UNIQUE"),
    ("DB-08", "Missing name (NULL)", replace(0, None), "NOT NULL"),
    ("DB-09", "Missing email (NULL)", replace(1, None), "NOT NULL"),
    ("DB-10", "Missing phone (NULL)", replace(2, None), "NOT NULL"),
    ("DB-11", "Missing course (NULL)", replace(3, None), "NOT NULL"),
    ("DB-12", "Blank name", replace(0, "   "), "CHECK"),
    ("DB-13", "Email without @", replace(1, "wrong.example.com"), "CHECK"),
    ("DB-14", "Phone with letters", replace(2, "98765abcde"), "CHECK"),
    ("DB-15", "Phone too short", replace(2, "12345"), "CHECK"),
    ("DB-16", "Impossible date 2026-02-30", replace(4, "2026-02-30"), "CHECK"),
    ("DB-17", "Date that is not a date", replace(4, "yesterday"), "CHECK"),
    ("DB-18", "Course not in courses table", replace(3, "Astrology"), "FOREIGN KEY"),
]


@pytest.mark.parametrize("case_id, scenario, row, constraint", CASES, ids=[c[0] for c in CASES])
def test_constraints(db, record, case_id, scenario, row, constraint):
    db.execute(INSERT, GOOD)
    record("database", case_id, scenario, f"rejected ({constraint})", outcome(db, INSERT, row))


def test_relationship(db, record):
    db.execute(INSERT, GOOD)
    record("database", "DB-19", "Delete a course that has students", "rejected (FOREIGN KEY)",
           outcome(db, "DELETE FROM courses WHERE course_name = 'BCA'"))
    duplicate_id = "INSERT INTO students VALUES (1, 'Two', 'two@example.com', '9876500011', 'BCA', '2026-12-01')"
    record("database", "DB-20", "Duplicate primary key", "rejected (UNIQUE)", outcome(db, duplicate_id))
