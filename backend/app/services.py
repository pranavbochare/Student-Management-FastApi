"""Business logic: the rules of the application, independent of HTTP details."""
import sqlite3
from datetime import date

from . import repository
from .errors import AppError
from .schemas import StudentIn


def _not_found(student_id: int) -> AppError:
    return AppError(404, "NOT_FOUND", f"No student with ID {student_id}")


def get_student(conn: sqlite3.Connection, student_id: int) -> dict:
    student = repository.select_student(conn, student_id)
    if student is None:
        raise _not_found(student_id)
    return student


def _prepare(conn: sqlite3.Connection, payload: StudentIn, default_date: str) -> dict:
    if payload.course not in repository.select_courses(conn):
        raise AppError(422, "VALIDATION_ERROR", "Please correct the highlighted input",
                       [{"field": "course", "message": "Unknown course"}])
    data = payload.model_dump()
    data["registration_date"] = (
        payload.registration_date.isoformat() if payload.registration_date else default_date
    )
    return data


def _translate(exc: sqlite3.IntegrityError) -> Exception:
    if "students.email" in str(exc):
        return AppError(409, "DUPLICATE_EMAIL", "A student with this email already exists",
                        [{"field": "email", "message": "Already registered"}])
    return exc


def create_student(conn: sqlite3.Connection, payload: StudentIn) -> dict:
    data = _prepare(conn, payload, date.today().isoformat())
    try:
        student_id = repository.insert_student(conn, data)
    except sqlite3.IntegrityError as exc:
        raise _translate(exc) from exc
    return get_student(conn, student_id)


def update_student(conn: sqlite3.Connection, student_id: int, payload: StudentIn) -> dict:
    current = get_student(conn, student_id)
    data = _prepare(conn, payload, current["registration_date"])
    try:
        repository.update_student(conn, student_id, data)
    except sqlite3.IntegrityError as exc:
        raise _translate(exc) from exc
    return get_student(conn, student_id)


def delete_student(conn: sqlite3.Connection, student_id: int) -> None:
    if not repository.delete_student(conn, student_id):
        raise _not_found(student_id)
