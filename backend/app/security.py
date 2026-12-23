"""Password hashing and signed, expiring access tokens (standard library only)."""
import base64
import hashlib
import hmac
import json
import os
import time

from . import config

ITERATIONS = 200_000


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    salt_hex, _ = stored.split("$", 1)
    return hmac.compare_digest(hash_password(password, bytes.fromhex(salt_hex)), stored)


def _sign(body: str) -> str:
    return hmac.new(config.SECRET_KEY.encode(), body.encode(), hashlib.sha256).hexdigest()


def create_token(username: str, role: str, ttl: int | None = None) -> str:
    ttl = config.TOKEN_TTL_SECONDS if ttl is None else ttl
    payload = {"sub": username, "role": role, "exp": int(time.time()) + ttl}
    body = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode()
    return f"{body}.{_sign(body)}"


def read_token(token: str) -> dict | None:
    """Return the payload, or None if the token is forged, malformed or expired."""
    try:
        body, signature = token.split(".", 1)
        if not hmac.compare_digest(signature.encode(), _sign(body).encode()):
            return None
        payload = json.loads(base64.urlsafe_b64decode(body))
    except (ValueError, UnicodeError):
        return None
    return payload if payload["exp"] > time.time() else None
