# Database Design

Database: `student_management` (SQLite). Full SQL: [`schema.sql`](../database/schema.sql), [`queries.sql`](../database/queries.sql).

## ER diagram

```mermaid
erDiagram
    COURSES ||--o{ STUDENTS : "has"
    COURSES {
        text course_name PK
    }
    STUDENTS {
        integer student_id PK
        text name
        text email UK
        text phone
        text course FK
        text registration_date
    }
    USERS {
        integer user_id PK
        text username UK
        text password_hash
        text role
    }
```
![alt text](<Student Management ER Diagram.png>)

`users` holds login accounts and is not related to the student records.

## Schema: `students`

| Column | Type | Rules |
|---|---|---|
| student_id | INTEGER | Primary key, auto-increment, never reused |
| name | TEXT | Required, 2–100 characters |
| email | TEXT | Required, unique (ignores case), basic email shape |
| phone | TEXT | Required, 10–15 digits, optional leading `+` |
| course | TEXT | Required, foreign key to `courses.course_name` |
| registration_date | TEXT (`YYYY-MM-DD`) | Required, real date, defaults to today |

## `courses`

| Column | Type | Rules |
|---|---|---|
| course_name | TEXT | Primary key, not blank |

## `users`

| Column | Type | Rules |
|---|---|---|
| user_id | INTEGER | Primary key |
| username | TEXT | Required, unique |
| password_hash | TEXT | Required; salted PBKDF2, never the plain password |
| role | TEXT | `admin` or `viewer` |

## Design notes
- **Why a `courses` table?** It stops spelling variants ("BCA", "B.C.A") and demonstrates a one-to-many relationship.
- **Validated twice on purpose:** the API gives friendly messages; database constraints protect data even if someone bypasses the API.
- **Phone numbers need not be unique**, since family members may share one.
- **Future dates** are rejected by the API, not by the database.
