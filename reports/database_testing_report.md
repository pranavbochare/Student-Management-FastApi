# Database Testing Report

- Generated: 2026-12-23 by `pytest` (do not edit by hand)
- Environment: Python 3.15.3, SQLite 3.53.4
- Result: **20 of 20 cases passed**

| ID | Scenario | Expected | Actual | Status |
|---|---|---|---|---|
| DB-01 | INSERT a student | 1 row | 1 row | PASS |
| DB-02 | SELECT by primary key | Neha Verma | Neha Verma | PASS |
| DB-03 | UPDATE course | 1 row changed | 1 row changed | PASS |
| DB-04 | DELETE the student | 0 rows | 0 rows | PASS |
| DB-05 | Deleted ID is not reused | ID 2 | ID 2 | PASS |
| DB-06 | Duplicate email | rejected (UNIQUE) | rejected (UNIQUE) | PASS |
| DB-07 | Duplicate email, different case | rejected (UNIQUE) | rejected (UNIQUE) | PASS |
| DB-08 | Missing name (NULL) | rejected (NOT NULL) | rejected (NOT NULL) | PASS |
| DB-09 | Missing email (NULL) | rejected (NOT NULL) | rejected (NOT NULL) | PASS |
| DB-10 | Missing phone (NULL) | rejected (NOT NULL) | rejected (NOT NULL) | PASS |
| DB-11 | Missing course (NULL) | rejected (NOT NULL) | rejected (NOT NULL) | PASS |
| DB-12 | Blank name | rejected (CHECK) | rejected (CHECK) | PASS |
| DB-13 | Email without @ | rejected (CHECK) | rejected (CHECK) | PASS |
| DB-14 | Phone with letters | rejected (CHECK) | rejected (CHECK) | PASS |
| DB-15 | Phone too short | rejected (CHECK) | rejected (CHECK) | PASS |
| DB-16 | Impossible date 2026-02-30 | rejected (CHECK) | rejected (CHECK) | PASS |
| DB-17 | Date that is not a date | rejected (CHECK) | rejected (CHECK) | PASS |
| DB-18 | Course not in courses table | rejected (FOREIGN KEY) | rejected (FOREIGN KEY) | PASS |
| DB-19 | Delete a course that has students | rejected (FOREIGN KEY) | rejected (FOREIGN KEY) | PASS |
| DB-20 | Duplicate primary key | rejected (UNIQUE) | rejected (UNIQUE) | PASS |
