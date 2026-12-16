from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

import logging
import os
import socket
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import admin, auth, chatbot, documents, results, university
from app.database import database_is_up, get_db
from app.deps import require_admin, require_student
from app.models import Application, Scholarship, StudentLogin
from app.responses import fail, ok
from app.security import decrypt_text, encrypt_text

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="GrantTrack API")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")
app.include_router(chatbot.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(results.router, prefix="/api/v1")


@app.on_event("startup")
def warm_up_chatbot():
    # Load the model now, so the first student does not wait for it.
    chatbot.get_bot()


# ---------- Input rules ----------
class StatusUpdate(BaseModel):
    status: Literal["pending", "under_review", "approved", "rejected"]


class ScholarshipCreate(BaseModel):
    roll_no: str = Field(pattern=r"^[a-z0-9]{6,20}$")
    address: str = Field(min_length=5, max_length=300)
    scholarship_type: Literal["merit_based", "need_based"]
    # Monthly family income in PKR. Required for need based (used for ranking).
    family_income: int | None = Field(default=None, ge=0, le=100_000_000)


# ---------- Error handlers (every error uses the same JSON format) ----------
@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    # FastAPI answers 422 by default. The project wants 400.
    msg = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors())
    return JSONResponse(status_code=400, content=fail(400, msg))


@app.exception_handler(StarletteHTTPException)
async def http_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code, content=fail(exc.status_code, str(exc.detail)))


@app.exception_handler(Exception)
async def generic_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content=fail(500, "Internal server error"))


# ---------- Helpers ----------
def own_ips() -> set:
    """Every IP address that belongs to this PC (used to decide local vs remote)."""
    ips = {"127.0.0.1", "::1"}

    configured = os.getenv("SERVER_IP")
    if configured:
        ips.add(configured)

    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("8.8.8.8", 80))  # no packet is actually sent
        ips.add(probe.getsockname()[0])
    except OSError:
        pass
    finally:
        probe.close()

    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass

    return ips


def summary(application: Application, scholarship: Scholarship) -> dict:
    return {
        "application_id": application.application_id,
        "scholarship_id": scholarship.scholarship_id,
        "roll_no": scholarship.roll_no,
        "full_name": scholarship.full_name,
        "scholarship_type": scholarship.scholarship_type,
        "cgpa": float(scholarship.cgpa) if scholarship.cgpa is not None else None,
        "status": application.status,
        "submitted_at": application.submitted_at.isoformat(),
    }


def my_record(scholarship: Scholarship, application: Application) -> dict:
    """The student's own record. The phone number is decrypted here, not in the database."""
    return {
        "scholarship_id": scholarship.scholarship_id,
        "application_id": application.application_id,
        "roll_no": scholarship.roll_no,
        "full_name": scholarship.full_name,
        "father_name": scholarship.father_name,
        "dob": scholarship.dob.isoformat(),
        "gender": scholarship.gender,
        "university_email": scholarship.university_email,
        "phone_number": decrypt_text(scholarship.phone_number),
        "department": scholarship.department,
        "degree_program": scholarship.degree_program,
        "current_semester": scholarship.current_semester,
        "cgpa": float(scholarship.cgpa) if scholarship.cgpa is not None else None,
        "enrollment_year": scholarship.enrollment_year,
        "address": scholarship.address,
        "scholarship_type": scholarship.scholarship_type,
        "family_income": scholarship.family_income,
        "status": application.status,
        "submitted_at": application.submitted_at.isoformat(),
    }


def find_application(db: Session, application_id: str) -> Application:
    application = db.get(Application, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return application


# ---------- Public routes ----------
@app.get("/api/v1/health")
def health():
    return ok({
        "hostname": socket.gethostname(),
        "ip": os.getenv("SERVER_IP", "unknown"),
        "database": database_is_up(),
    })


@app.get("/api/v1/whoami")
def whoami(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    client_port = request.client.port if request.client else None
    verdict = "local" if client_ip in own_ips() else "remote"
    return ok({
        "client_ip": client_ip,
        "client_port": client_port,
        "server_ip": os.getenv("SERVER_IP", "unknown"),
        "connection": verdict,
    })


# ---------- Student routes (logged in, role "user") ----------
@app.get("/api/v1/university/students/{roll_no}")
def lookup_university_record(
    roll_no: str,
    user: dict = Depends(require_student),
    db: Session = Depends(get_db),
):
    """Shows the student their university data before they apply (read-only on the form)."""
    login = db.get(StudentLogin, user["email"])
    if login is None:
        raise HTTPException(status_code=401, detail="Account no longer exists")
    if roll_no.lower() != login.roll_no:
        raise HTTPException(status_code=403, detail="You can only look up your own roll number")
    student = university.find_by_roll_no(db, login.roll_no)
    if student is None:
        raise HTTPException(status_code=404, detail="Roll number not found in university records")
    return ok({
        "roll_no": student.roll_no,
        "full_name": student.full_name,
        "father_name": student.father_name,
        "dob": student.dob.isoformat(),
        "gender": student.gender,
        "university_email": student.university_email,
        "phone_number": student.phone_number,
        "department": student.department,
        "degree_program": student.degree_program,
        "current_semester": student.current_semester,
        "cgpa": float(student.cgpa) if student.cgpa is not None else None,
        "enrollment_year": student.enrollment_year,
    })


@app.post("/api/v1/scholarships", status_code=201)
def create_scholarship(
    payload: ScholarshipCreate,
    user: dict = Depends(require_student),
    db: Session = Depends(get_db),
):
    results.ensure_open(db, "Applying")
    if payload.scholarship_type == "need_based" and payload.family_income is None:
        raise HTTPException(status_code=400, detail="family_income: required for need based scholarships")

    login = db.get(StudentLogin, user["email"])
    if login is None:
        raise HTTPException(status_code=401, detail="Account no longer exists")
    # A student may only create a record for their own roll number.
    if payload.roll_no != login.roll_no:
        raise HTTPException(status_code=403, detail="You can only apply with your own roll number")

    # University data is fetched, never typed in by the student.
    student = university.find_by_roll_no(db, payload.roll_no)
    if student is None:
        raise HTTPException(status_code=404, detail="Roll number not found in university records")

    if db.query(Scholarship).filter(Scholarship.roll_no == payload.roll_no).first():
        raise HTTPException(status_code=400, detail="You have already applied")

    scholarship = Scholarship(
        roll_no=student.roll_no,
        full_name=student.full_name,
        father_name=student.father_name,
        dob=student.dob,
        gender=student.gender,
        university_email=student.university_email,
        phone_number=encrypt_text(student.phone_number),   # encrypted at rest
        department=student.department,
        degree_program=student.degree_program,
        current_semester=student.current_semester,
        cgpa=student.cgpa,
        enrollment_year=student.enrollment_year,
        address=payload.address,
        scholarship_type=payload.scholarship_type,
        family_income=payload.family_income if payload.scholarship_type == "need_based" else None,
    )
    db.add(scholarship)
    db.flush()  # the database now makes the SCH-xxx id

    application = Application(scholarship_id=scholarship.scholarship_id)
    db.add(application)
    db.commit()
    db.refresh(scholarship)
    db.refresh(application)
    return ok(my_record(scholarship, application))


@app.get("/api/v1/scholarships/me")
def get_my_scholarship(user: dict = Depends(require_student), db: Session = Depends(get_db)):
    results.finalize_if_due(db)   # results appear the moment the deadline passes
    login = db.get(StudentLogin, user["email"])
    scholarship = (
        db.query(Scholarship).filter(Scholarship.roll_no == login.roll_no).first()
        if login else None
    )
    if scholarship is None:
        raise HTTPException(status_code=404, detail="You have not applied yet")
    application = (
        db.query(Application)
        .filter(Application.scholarship_id == scholarship.scholarship_id)
        .first()
    )
    record = my_record(scholarship, application)
    record["documents_uploaded"] = documents.find_documents(db, scholarship) is not None
    return ok(record)


# ---------- Admin-only routes (role "admin") ----------
@app.get("/api/v1/admin/summary")
def admin_summary(_: dict = Depends(require_admin), db: Session = Depends(get_db)):
    total_scholarships = db.query(func.count(Scholarship.scholarship_id)).scalar()
    by_status = {"pending": 0, "under_review": 0, "approved": 0, "rejected": 0}
    for status, count in db.query(Application.status, func.count()).group_by(Application.status):
        by_status[status] = count
    return ok({
        "total_scholarships": total_scholarships,
        "total_applications": sum(by_status.values()),
        "applications_by_status": by_status,
    })


@app.get("/api/v1/applications")
def list_applications(_: dict = Depends(require_admin), db: Session = Depends(get_db)):
    rows = (
        db.query(Application, Scholarship)
        .join(Scholarship, Application.scholarship_id == Scholarship.scholarship_id)
        .order_by(Application.submitted_at)
        .all()
    )
    return ok([summary(a, s) for a, s in rows])


@app.get("/api/v1/applications/{application_id}")
def get_application(application_id: str, _: dict = Depends(require_admin), db: Session = Depends(get_db)):
    application = find_application(db, application_id)
    scholarship = db.get(Scholarship, application.scholarship_id)
    return ok(summary(application, scholarship))


@app.patch("/api/v1/applications/{application_id}")
def update_status(
    application_id: str,
    payload: StatusUpdate,
    _: dict = Depends(require_admin),
    db: Session = Depends(get_db),
):
    application = find_application(db, application_id)
    application.status = payload.status
    db.commit()
    scholarship = db.get(Scholarship, application.scholarship_id)
    return ok(summary(application, scholarship))


@app.delete("/api/v1/applications/{application_id}")
def delete_application(application_id: str, _: dict = Depends(require_admin), db: Session = Depends(get_db)):
    application = find_application(db, application_id)
    db.delete(application)
    db.commit()
    return ok({"deleted": application_id})
