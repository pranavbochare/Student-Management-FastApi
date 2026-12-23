"""Settings, overridable through environment variables."""
import os
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_FILE = ROOT / "database" / "schema.sql"
SEED_FILE = ROOT / "database" / "seed.sql"
FRONTEND_DIR = ROOT / "frontend"

DB_PATH = Path(os.getenv("STUDENT_DB", ROOT / "database" / "student_management.db"))
LOAD_SAMPLE_DATA = os.getenv("LOAD_SAMPLE_DATA", "1") == "1"

# A random key means tokens expire on restart. Set SECRET_KEY to keep them.
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
TOKEN_TTL_SECONDS = 60 * 60

# DEMO credentials for local learning only. Override before sharing a deployment.
DEMO_USERS = (
    ("admin", os.getenv("ADMIN_PASSWORD", "admin123"), "admin"),
    ("viewer", os.getenv("VIEWER_PASSWORD", "viewer123"), "viewer"),
)
