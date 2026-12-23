"""API endpoints and application setup."""
import logging
import sqlite3
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Path, Query, Response
from fastapi.security import HTTPBearer
from fastapi.staticfiles import StaticFiles

from . import config, repository, services
from .database import get_db, init_db
from .errors import AppError, register_error_handlers
from .middleware import register_middleware
from .schemas import LoginIn, Student, StudentIn, TokenOut
from .security import create_token, verify_password

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

Db = Annotated[sqlite3.Connection, Depends(get_db)]
StudentId = Annotated[int, Path(ge=1, le=2**63 - 1)]

public = APIRouter(prefix="/api")
# HTTPBearer only adds the "Authorize" button in Swagger; the middleware does the checking.
private = APIRouter(prefix="/api", dependencies=[Depends(HTTPBearer(auto_error=False))])


@public.get("/health", tags=["System"])
def health():
    return {"status": "ok"}


@public.post("/auth/login", response_model=TokenOut, tags=["Auth"])
def login(payload: LoginIn, db: Db):
    user = repository.select_user(db, payload.username)
    if user is None or not verify_password(payload.password, user["password_hash"]):
        raise AppError(401, "INVALID_LOGIN", "Wrong username or password")
    return TokenOut(access_token=create_token(user["username"], user["role"]), role=user["role"])


@private.get("/courses", response_model=list[str], tags=["Courses"])
def list_courses(db: Db):
    return repository.select_courses(db)


@private.post("/students", response_model=Student, status_code=201, tags=["Students"])
def add_student(payload: StudentIn, db: Db):
    return services.create_student(db, payload)


@private.get("/students", response_model=list[Student], tags=["Students"])
def view_students(db: Db, search: Annotated[str | None, Query(max_length=100)] = None):
    """All students, or those matching a name (partial) or an exact ID."""
    return repository.select_students(db, search.strip() if search else None)


@private.get("/students/{student_id}", response_model=Student, tags=["Students"])
def view_student(student_id: StudentId, db: Db):
    return services.get_student(db, student_id)


@private.put("/students/{student_id}", response_model=Student, tags=["Students"])
def edit_student(student_id: StudentId, payload: StudentIn, db: Db):
    return services.update_student(db, student_id, payload)


@private.delete("/students/{student_id}", status_code=204, tags=["Students"])
def remove_student(student_id: StudentId, db: Db):
    services.delete_student(db, student_id)
    return Response(status_code=204)


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="Student Management System", version="1.0.0", lifespan=lifespan)
    register_middleware(app)
    register_error_handlers(app)
    app.include_router(public)
    app.include_router(private)
    # Mounted last so that /api and /docs are matched first.
    app.mount("/", StaticFiles(directory=config.FRONTEND_DIR, html=True), name="frontend")
    return app


app = create_app()
