import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import bcrypt
import jwt
from cryptography.fernet import Fernet, InvalidToken
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# ---------- Settings (all secrets come from .env, never from the code) ----------
JWT_SECRET = os.getenv("JWT_SECRET")
FERNET_KEY = os.getenv("FERNET_KEY")

if not JWT_SECRET or len(JWT_SECRET) < 32:
    raise RuntimeError("JWT_SECRET is missing or too short in .env (use at least 32 characters)")
if not FERNET_KEY:
    raise RuntimeError("FERNET_KEY is missing in .env")

JWT_ALGORITHM = "HS256"
# The manual asks for 15-30 minutes, so the value is kept inside that range.
JWT_EXPIRE_MINUTES = min(30, max(15, int(os.getenv("JWT_EXPIRE_MINUTES", "20"))))

COOKIE_NAME = "token"
# false on plain HTTP (Phases 1-2). Set to true once HTTPS is on (Phase 3).
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"

_fernet = Fernet(FERNET_KEY.encode())


# ---------- Passwords (bcrypt) ----------
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8"))
    except ValueError:
        return False


# Used when the e-mail does not exist, so a wrong e-mail and a wrong password
# take about the same time and the answer does not reveal which one was wrong.
DUMMY_HASH = hash_password("not-a-real-password")


# ---------- JWT ----------
def create_token(email: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    claims = {
        "sub": email,
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(claims, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    """Checks the signature and the expiry. Raises a jwt exception if anything is wrong."""
    return jwt.decode(
        token,
        JWT_SECRET,
        algorithms=[JWT_ALGORITHM],
        options={"require": ["exp", "sub", "role"]},
    )


# ---------- Encryption at rest (Fernet) ----------
def encrypt_text(plain: str | None) -> str | None:
    if plain is None:
        return None
    return _fernet.encrypt(plain.encode("utf-8")).decode("utf-8")


def decrypt_text(stored: str | None) -> str | None:
    if stored is None:
        return None
    try:
        return _fernet.decrypt(stored.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        # An old row that was saved before encryption was added (plain text).
        return stored
