from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
security = HTTPBearer(auto_error=False)
RUNTIME_DIR = Path(__file__).resolve().parents[1] / "runtime"
AUTH_DB = RUNTIME_DIR / "auth.db"
SESSION_HOURS = 12

Role = Literal["safety_operator", "safety_supervisor", "admin"]


class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=8, max_length=200)


class AuthUser(BaseModel):
    user_id: int
    username: str
    display_name: str
    role: Role


def _connect() -> sqlite3.Connection:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(AUTH_DB, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA journal_mode=WAL")
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            display_name TEXT NOT NULL,
            role TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
            token_hash TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            revoked_at TEXT,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        );
        CREATE TABLE IF NOT EXISTS auth_audit (
            audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            action TEXT NOT NULL,
            occurred_at TEXT NOT NULL
        );
        """
    )
    _bootstrap_user(connection)
    return connection


def _password_hash(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310_000).hex()


def _bootstrap_user(connection: sqlite3.Connection) -> None:
    if connection.execute("SELECT 1 FROM users LIMIT 1").fetchone():
        return
    username = os.getenv("SAFETWIN_BOOTSTRAP_USER", "safety.admin")
    password = os.getenv("SAFETWIN_BOOTSTRAP_PASSWORD", "SafeTwin@2026")
    salt = secrets.token_bytes(32)
    connection.execute(
        "INSERT INTO users(username, display_name, role, password_salt, password_hash, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (username, "Safety Administrator", "admin", salt.hex(), _password_hash(password, salt), datetime.now(timezone.utc).isoformat()),
    )
    connection.commit()


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(security)) -> AuthUser:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Authentication required.")
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as connection:
        row = connection.execute(
            """SELECT u.user_id, u.username, u.display_name, u.role
               FROM sessions s JOIN users u ON u.user_id = s.user_id
               WHERE s.token_hash = ? AND s.revoked_at IS NULL AND s.expires_at > ? AND u.active = 1""",
            (_token_hash(credentials.credentials), now),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=401, detail="Session expired or invalid.")
    return AuthUser(**dict(row))


def require_supervisor(user: AuthUser = Depends(current_user)) -> AuthUser:
    if user.role not in {"safety_supervisor", "admin"}:
        raise HTTPException(status_code=403, detail="Safety supervisor authorization required.")
    return user


@router.post("/login")
def login(request: LoginRequest) -> dict[str, object]:
    now = datetime.now(timezone.utc)
    with _connect() as connection:
        row = connection.execute("SELECT * FROM users WHERE lower(username) = lower(?) AND active = 1", (request.username.strip(),)).fetchone()
        valid = False
        if row is not None:
            expected = _password_hash(request.password, bytes.fromhex(row["password_salt"]))
            valid = hmac.compare_digest(expected, row["password_hash"])
        connection.execute("INSERT INTO auth_audit(username, action, occurred_at) VALUES (?, ?, ?)", (request.username.strip(), "login_success" if valid else "login_failed", now.isoformat()))
        if not valid or row is None:
            connection.commit()
            raise HTTPException(status_code=401, detail="Invalid username or password.")
        token = secrets.token_urlsafe(48)
        expires_at = now + timedelta(hours=SESSION_HOURS)
        connection.execute("DELETE FROM sessions WHERE expires_at <= ? OR revoked_at IS NOT NULL", (now.isoformat(),))
        connection.execute("INSERT INTO sessions(token_hash, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)", (_token_hash(token), row["user_id"], now.isoformat(), expires_at.isoformat()))
        connection.commit()
        user = AuthUser(user_id=row["user_id"], username=row["username"], display_name=row["display_name"], role=row["role"])
    return {"access_token": token, "token_type": "bearer", "expires_at": expires_at.isoformat(), "user": user.model_dump()}


@router.get("/me", response_model=AuthUser)
def me(user: AuthUser = Depends(current_user)) -> AuthUser:
    return user


@router.post("/logout")
def logout(credentials: HTTPAuthorizationCredentials | None = Depends(security), user: AuthUser = Depends(current_user)) -> dict[str, str]:
    assert credentials is not None
    with _connect() as connection:
        connection.execute("UPDATE sessions SET revoked_at = ? WHERE token_hash = ?", (datetime.now(timezone.utc).isoformat(), _token_hash(credentials.credentials)))
        connection.execute("INSERT INTO auth_audit(username, action, occurred_at) VALUES (?, 'logout', ?)", (user.username, datetime.now(timezone.utc).isoformat()))
        connection.commit()
    return {"status": "logged_out"}
