"""Test fixtures, plus a recorder that writes the testing reports from real results."""
import os
import platform
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["LOAD_SAMPLE_DATA"] = "0"

from fastapi.testclient import TestClient  # noqa: E402

from backend.app import config  # noqa: E402
from backend.app.main import create_app  # noqa: E402

RESULTS: dict[str, list] = {"database": [], "api": []}


@pytest.fixture
def record():
    def _record(kind, case_id, scenario, expected, actual):
        passed = str(expected) == str(actual)
        RESULTS[kind].append((case_id, scenario, expected, actual, "PASS" if passed else "FAIL"))
        assert passed, f"{case_id} {scenario}: expected {expected}, got {actual}"

    return _record


@pytest.fixture
def db():
    conn = sqlite3.connect(":memory:")
    conn.executescript(config.SCHEMA_FILE.read_text(encoding="utf-8"))
    yield conn
    conn.close()


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.db")
    with TestClient(create_app()) as test_client:
        yield test_client


def _auth(client, username, password):
    token = client.post("/api/auth/login", json={"username": username, "password": password}).json()
    return {"Authorization": f"Bearer {token['access_token']}"}


@pytest.fixture
def admin(client):
    return _auth(client, "admin", "admin123")


@pytest.fixture
def viewer(client):
    return _auth(client, "viewer", "viewer123")


def pytest_sessionfinish(session):
    titles = {"database": "Database Testing Report", "api": "API Testing Report"}
    for kind, rows in RESULTS.items():
        if not rows:
            continue
        passed = sum(r[4] == "PASS" for r in rows)
        cell = lambda v: str(v).replace("|", "\\|")
        lines = [
            f"# {titles[kind]}", "",
            f"- Generated: {datetime.now():%Y-%m-%d} by `pytest` (do not edit by hand)",
            f"- Environment: Python {platform.python_version()}, SQLite {sqlite3.sqlite_version}",
            f"- Result: **{passed} of {len(rows)} cases passed**", "",
            "| ID | Scenario | Expected | Actual | Status |",
            "|---|---|---|---|---|",
            *("| " + " | ".join(map(cell, row)) + " |" for row in rows),
        ]
        (ROOT / "reports").mkdir(exist_ok=True)
        (ROOT / "reports" / f"{kind}_testing_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
