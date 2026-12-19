"""Email/password accounts with salted scrypt hashes and signed, expiring tokens.

Standard library only, so no new dependencies are needed.
"""

import base64
import hashlib
import hmac
import json
import logging
import secrets
import time
from uuid import uuid4

from fastapi import Header, HTTPException

from backend.config import ROOT, get_settings
from backend.database import store

logger = logging.getLogger(__name__)
SECRET_FILE = ROOT / "backend" / "database" / ".auth_secret"


def initialize_users() -> None:
    with store.connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                email TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at REAL NOT NULL
            )
            """
        )


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, salt_hex, digest_hex = stored.split("$")
        digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False


def _secret() -> bytes:
    configured = get_settings().auth_secret
    if configured:
        return configured.encode()
    if not SECRET_FILE.exists():
        SECRET_FILE.parent.mkdir(parents=True, exist_ok=True)
        SECRET_FILE.write_text(secrets.token_hex(32))
    return SECRET_FILE.read_text().strip().encode()


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def create_token(user: dict) -> str:
    payload = {
        "sub": user["user_id"],
        "exp": time.time() + get_settings().auth_token_hours * 3600,
    }
    body = _b64(json.dumps(payload).encode())
    signature = _b64(hmac.new(_secret(), body.encode(), hashlib.sha256).digest())
    return f"{body}.{signature}"


def _user_from_token(token: str) -> dict | None:
    try:
        body, signature = token.split(".")
        expected = _b64(hmac.new(_secret(), body.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(signature, expected):
            return None
        payload = json.loads(_unb64(body))
        if payload["exp"] < time.time():
            return None
        with store.connect() as connection:
            row = connection.execute(
                "SELECT user_id, email, name FROM users WHERE user_id = ?", (payload["sub"],)
            ).fetchone()
        return dict(row) if row else None
    except Exception:
        return None


def require_user(authorization: str | None = Header(default=None)) -> dict:
    """FastAPI dependency: returns the signed-in user or raises 401."""
    if authorization and authorization.lower().startswith("bearer "):
        user = _user_from_token(authorization[7:].strip())
        if user:
            return user
    raise HTTPException(status_code=401, detail="Please sign in to continue.")


def register_user(email: str, name: str, password: str) -> dict:
    user = {"user_id": uuid4().hex, "email": email, "name": name}
    try:
        with store.connect() as connection:
            connection.execute(
                "INSERT INTO users (user_id, email, name, password_hash, created_at) VALUES (?, ?, ?, ?, ?)",
                (user["user_id"], email, name, hash_password(password), time.time()),
            )
    except Exception as error:
        if "UNIQUE" in str(error):
            raise HTTPException(status_code=409, detail="An account with this email already exists.") from error
        raise
    return user


def authenticate(email: str, password: str) -> dict:
    with store.connect() as connection:
        row = connection.execute(
            "SELECT user_id, email, name, password_hash FROM users WHERE email = ?", (email,)
        ).fetchone()
    # Same error for unknown email and wrong password, so accounts can't be probed.
    if not row or not verify_password(password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password.")
    return {"user_id": row["user_id"], "email": row["email"], "name": row["name"]}