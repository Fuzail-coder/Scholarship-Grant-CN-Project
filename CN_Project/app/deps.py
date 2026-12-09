import jwt
from fastapi import Depends, HTTPException, Request

from app.security import COOKIE_NAME, decode_token


def get_current_user(request: Request) -> dict:
    """401 = not logged in (no cookie, bad signature or expired token)."""
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise HTTPException(status_code=401, detail="Not logged in")
    try:
        claims = decode_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Session expired, please log in again")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    return {"email": claims["sub"], "role": claims["role"]}


def require_student(user: dict = Depends(get_current_user)) -> dict:
    """403 = logged in, but not a student."""
    if user["role"] != "user":
        raise HTTPException(status_code=403, detail="Students only")
    return user


def require_admin(user: dict = Depends(get_current_user)) -> dict:
    """403 = logged in, but not an admin."""
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admins only")
    return user
