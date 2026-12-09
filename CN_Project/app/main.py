# FastAPI application routes, error handlers, and network inspection endpoints.
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

import os
import socket
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.database import database_is_up, get_db
from app.models import Application, Scholarship

app = FastAPI()


# ---------- Reply format ----------
def ok(data=None):
    return {"success": True, "data": data, "error": None}


def fail(code, message):
    return {"success": False, "data": None, "error": {"code": code, "message": message}}


# ---------- Input rules ----------
class StatusUpdate(BaseModel):
    status: Literal["pending", "under_review", "approved", "rejected"]


# ---------- Error handlers ----------
@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    # FastAPI uses 422 by default. The project wants 400.
    msg = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors())
    return JSONResponse(status_code=400, content=fail(400, msg))


@app.exception_handler(StarletteHTTPException)
async def http_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code, content=fail(exc.status_code, str(exc.detail)))


@app.exception_handler(Exception)
async def generic_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content=fail(500, "Internal server error"))


# ---------- Helpers ----------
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


def own_ips() -> set:
    """Every IP address that belongs to this PC (used to decide local vs remote)."""
    ips = {"127.0.0.1", "::1"}

    configured = os.getenv("SERVER_IP")
    if configured:
        ips.add(configured)

    # The IP this PC currently uses on the network (no packet is actually sent).
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("8.8.8.8", 80))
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


def find_application(db: Session, application_id: str) -> Application:
    application = db.get(Application, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return application


# ---------- Routes ----------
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


@app.get("/api/v1/applications")
def list_applications(db: Session = Depends(get_db)):
    rows = (
        db.query(Application, Scholarship)
        .join(Scholarship, Application.scholarship_id == Scholarship.scholarship_id)
        .order_by(Application.submitted_at)
        .all()
    )
    return ok([summary(a, s) for a, s in rows])


@app.get("/api/v1/applications/{application_id}")
def get_application(application_id: str, db: Session = Depends(get_db)):
    application = find_application(db, application_id)
    scholarship = db.get(Scholarship, application.scholarship_id)
    return ok(summary(application, scholarship))


@app.patch("/api/v1/applications/{application_id}")
def update_status(application_id: str, payload: StatusUpdate, db: Session = Depends(get_db)):
    application = find_application(db, application_id)
    application.status = payload.status
    db.commit()
    scholarship = db.get(Scholarship, application.scholarship_id)
    return ok(summary(application, scholarship))


@app.delete("/api/v1/applications/{application_id}")
def delete_application(application_id: str, db: Session = Depends(get_db)):
    application = find_application(db, application_id)
    db.delete(application)
    db.commit()
    return ok({"deleted": application_id})