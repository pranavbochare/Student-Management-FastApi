"""Middleware: runs around every request, before and after the backend code."""
import logging
import time
import uuid

from fastapi import FastAPI, Request

from .errors import error_response
from .security import read_token

logger = logging.getLogger("student_api")

PUBLIC_API_PATHS = {"/api/auth/login", "/api/health"}
SAFE_METHODS = {"GET", "HEAD"}


def register_middleware(app: FastAPI) -> None:
    # The function registered LAST runs FIRST.

    @app.middleware("http")
    async def authenticate_and_authorize(request: Request, call_next):
        path = request.url.path
        if path.startswith("/api/") and path not in PUBLIC_API_PATHS:
            scheme, _, token = request.headers.get("Authorization", "").partition(" ")
            user = read_token(token) if scheme.lower() == "bearer" else None
            if user is None:  # authentication: who are you?
                return error_response(401, "UNAUTHORIZED", "Please log in to continue")
            if request.method not in SAFE_METHODS and user["role"] != "admin":  # authorization
                return error_response(403, "FORBIDDEN", "Only an admin can change records")
            request.state.user = user
        return await call_next(request)

    @app.middleware("http")
    async def handle_request(request: Request, call_next):
        request_id = uuid.uuid4().hex[:12]
        started = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:  # last safety net: log the detail, hide it from the client
            logger.exception("Unhandled error [%s]", request_id)
            response = error_response(500, "SERVER_ERROR", "Something went wrong on the server")
        elapsed_ms = (time.perf_counter() - started) * 1000
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        logger.info(
            "%s %s -> %s (%.1f ms) [%s]",
            request.method, request.url.path, response.status_code, elapsed_ms, request_id,
        )
        return response
