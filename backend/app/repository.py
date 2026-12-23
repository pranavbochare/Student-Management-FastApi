"""All SQL lives here. Values are always passed as parameters (no SQL injection)."""
import sqlite3

COLUMNS = "student_id, name, email, phone, course, registration_date"


def insert_student(conn: sqlite3.Connection, data: dict) -> int:
    with conn:  # commits on success, rolls back on error
        cursor = conn.execute(
            "INSERT INTO students (name, email, phone, course, registration_date) "
            "VALUES (:name, :email, :phone, :course, :registration_date)",
            data,
        )
    return cursor.lastrowid


def select_students(conn: sqlite3.Connection, search: str | None = None) -> list[dict]:
    sql = f"SELECT {COLUMNS} FROM students"
    params: list = []
    if search:
        escaped = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        sql += " WHERE name LIKE ? ESCAPE '\\'"
        params.append(f"%{escaped}%")
        # IDs longer than 18 digits do not fit a SQLite integer.
        if search.isascii() and search.isdigit() and len(search) <= 18:
            sql += " OR student_id = ?"
            params.append(int(search))
    sql += " ORDER BY student_id"
    return [dict(row) for row in conn.execute(sql, params)]


def select_student(conn: sqlite3.Connection, student_id: int) -> dict | None:
    row = conn.execute(f"SELECT {COLUMNS} FROM students WHERE student_id = ?", (student_id,)).fetchone()
    return dict(row) if row else None


def update_student(conn: sqlite3.Connection, student_id: int, data: dict) -> None:
    with conn:
        conn.execute(
            "UPDATE students SET name = :name, email = :email, phone = :phone, "
            "course = :course, registration_date = :registration_date WHERE student_id = :student_id",
            {**data, "student_id": student_id},
        )


def delete_student(conn: sqlite3.Connection, student_id: int) -> bool:
    with conn:
        cursor = conn.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
    return cursor.rowcount == 1


def select_courses(conn: sqlite3.Connection) -> list[str]:
    return [row[0] for row in conn.execute("SELECT course_name FROM courses ORDER BY course_name")]


def select_user(conn: sqlite3.Connection, username: str) -> sqlite3.Row | None:
    return conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
