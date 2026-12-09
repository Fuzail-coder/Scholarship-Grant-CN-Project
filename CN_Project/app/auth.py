from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from app import university
from app.database import get_db
from app.deps import get_current_user
from app.models import AdminLogin, StudentLogin
from app.responses import ok
from app.security import (
    COOKIE_NAME,
    COOKIE_SECURE,
    DUMMY_HASH,
    JWT_EXPIRE_MINUTES,
    create_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])


# ---------- Input rules (Pydantic) ----------
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=64)


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(min_length=1, max_length=64)
    new_password: str = Field(min_length=8, max_length=64)


# ---------- Routes ----------
@router.post("/register", status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower()

    # The e-mail must exist in the university records, otherwise no account.
    student = university.find_by_email(db, email)
    if student is None:
        raise HTTPException(status_code=404, detail="E-mail not found in university records")

    already = (
        db.get(StudentLogin, email)
        or db.query(StudentLogin).filter(StudentLogin.roll_no == student.roll_no).first()
    )
    if already:
        raise HTTPException(status_code=400, detail="An account already exists for this student")

    db.add(StudentLogin(
        student_email=email,
        roll_no=student.roll_no,
        password_hash=hash_password(payload.password),
    ))
    db.commit()
    return ok({"email": email, "roll_no": student.roll_no})


@router.post("/login")
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)):
    email = payload.email.lower()

    role = None
    stored_hash = DUMMY_HASH
    student = db.get(StudentLogin, email)
    if student:
        role, stored_hash = "user", student.password_hash
    else:
        admin = db.get(AdminLogin, email)
        if admin:
            role, stored_hash = "admin", admin.password_hash

    password_ok = verify_password(payload.password, stored_hash)
    if role is None or not password_ok:
        # Same message for "no such e-mail" and "wrong password".
        raise HTTPException(status_code=401, detail="Invalid e-mail or password")

    token = create_token(email, role)
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,              # JavaScript cannot read it
        secure=COOKIE_SECURE,       # false on HTTP, true once HTTPS is on
        samesite="strict",
        max_age=JWT_EXPIRE_MINUTES * 60,
        path="/",
    )
    return ok({"email": email, "role": role})


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
    )
    return ok({"logged_out": True})


@router.post("/change-password")
def change_password(
    payload: ChangePasswordRequest,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    account = (
        db.get(StudentLogin, user["email"])
        if user["role"] == "user"
        else db.get(AdminLogin, user["email"])
    )
    if account is None:
        raise HTTPException(status_code=401, detail="Account no longer exists")
    if not verify_password(payload.old_password, account.password_hash):
        raise HTTPException(status_code=400, detail="Old password is incorrect")

    account.password_hash = hash_password(payload.new_password)
    db.commit()
    return ok({"password_changed": True})


@router.get("/me")
def me(user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    data = {"email": user["email"], "role": user["role"]}
    if user["role"] == "user":
        student = db.get(StudentLogin, user["email"])
        data["roll_no"] = student.roll_no if student else None
    return ok(data)
