"""
Admin dashboard routes (Phase 2). Every route needs the "admin" role.

What an admin can do:
  * view every request (read-only: student data is never edited here),
  * open a student's uploaded file and discard it if it is irrelevant
    (the student then uploads only that document again),
  * cancel a request (status "cancelled", the record is kept),
  * set the deadline and the number of scholarships (see app/results.py),
  * add, edit and delete chatbot questions and answers for students.
"""
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import func
from sqlalchemy.orm import Session

from app import chatbot, documents, results
from app.database import get_db
from app.deps import require_admin
from app.models import Application, ChatbotFaq, Scholarship
from app.responses import ok
from app.security import decrypt_text

router = APIRouter(prefix="/admin", tags=["admin"])

STATUSES = ["pending", "approved", "rejected", "cancelled"]   # pending = Submitted


# ---------- Helpers ----------
def load_request(db: Session, application_id: str) -> tuple:
    application = db.get(Application, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    scholarship = db.get(Scholarship, application.scholarship_id)
    return application, scholarship


def documents_view(db: Session, scholarship: Scholarship) -> list:
    """One entry per required document: file name or null (missing / discarded)."""
    row = documents.find_documents(db, scholarship)
    out = []
    for field, (column, _) in documents.fields_for(scholarship.scholarship_type).items():
        stored = getattr(row, column) if row else None
        out.append({
            "field": field,
            "file_name": Path(stored).name if stored else None,
            "on_server": bool(stored) and documents.disk_path(stored).is_file(),
        })
    return out


def request_detail(db: Session, application: Application, scholarship: Scholarship) -> dict:
    rank = results.ranks_by_application(db).get(application.application_id)
    return {
        "rank": rank,
        "family_income": scholarship.family_income,
        "application_id": application.application_id,
        "scholarship_id": scholarship.scholarship_id,
        "status": application.status,
        "submitted_at": application.submitted_at.isoformat(),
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
        "documents": documents_view(db, scholarship),
    }


def document_column(scholarship: Scholarship, field: str) -> str:
    fields = documents.fields_for(scholarship.scholarship_type)
    if field not in fields:
        raise HTTPException(status_code=404, detail="Unknown document for this scholarship type")
    return fields[field][0]


# ---------- Requests ----------
@router.get("/dashboard")
def dashboard(_: dict = Depends(require_admin), db: Session = Depends(get_db)):
    """Counts + settings + every request in one call (the dashboard's first screen)."""
    results.finalize_if_due(db)
    ranks = results.ranks_by_application(db)
    by_status = {s: 0 for s in STATUSES}
    for status, count in db.query(Application.status, func.count()).group_by(Application.status):
        by_status[status] = count

    rows = (
        db.query(Application, Scholarship)
        .join(Scholarship, Application.scholarship_id == Scholarship.scholarship_id)
        .order_by(Application.submitted_at.desc())
        .all()
    )
    requests = []
    for application, scholarship in rows:
        docs = documents_view(db, scholarship)
        requests.append({
            "application_id": application.application_id,
            "scholarship_id": scholarship.scholarship_id,
            "roll_no": scholarship.roll_no,
            "full_name": scholarship.full_name,
            "scholarship_type": scholarship.scholarship_type,
            "cgpa": float(scholarship.cgpa) if scholarship.cgpa is not None else None,
            "family_income": scholarship.family_income,
            "rank": ranks.get(application.application_id),
            "status": application.status,
            "submitted_at": application.submitted_at.isoformat(),
            "documents_on_file": sum(1 for d in docs if d["file_name"]),
            "documents_required": len(docs),
        })
    return ok({
        "settings": results.settings_out(results.get_settings(db)),
        "total_scholarships": db.query(func.count(Scholarship.scholarship_id)).scalar(),
        "total_applications": sum(by_status.values()),
        "applications_by_status": by_status,
        "requests": requests,
    })


@router.get("/requests/{application_id}")
def get_request(application_id: str, _: dict = Depends(require_admin), db: Session = Depends(get_db)):
    results.finalize_if_due(db)
    application, scholarship = load_request(db, application_id)
    return ok(request_detail(db, application, scholarship))


@router.post("/requests/{application_id}/cancel")
def cancel_request(application_id: str, admin: dict = Depends(require_admin), db: Session = Depends(get_db)):
    results.ensure_open(db, "Cancelling")
    application, scholarship = load_request(db, application_id)
    if application.status == "cancelled":
        raise HTTPException(status_code=400, detail="This request is already cancelled")
    application.status = "cancelled"
    db.commit()
    return ok(request_detail(db, application, scholarship))


@router.get("/requests/{application_id}/documents/{field}")
def view_document(
    application_id: str,
    field: str,
    _: dict = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Sends the uploaded file so the admin can check it (opens in the browser)."""
    _, scholarship = load_request(db, application_id)
    column = document_column(scholarship, field)
    row = documents.find_documents(db, scholarship)
    stored = getattr(row, column) if row else None
    if not stored:
        raise HTTPException(status_code=404, detail="This document has not been uploaded")
    path = documents.disk_path(stored)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="The file is missing on the server")
    return FileResponse(path, filename=path.name, content_disposition_type="inline")


@router.delete("/requests/{application_id}/documents/{field}")
def discard_document(
    application_id: str,
    field: str,
    _: dict = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Removes an irrelevant file: the file is deleted from disk and its path set to NULL.
    The student sees it as missing and uploads only that document again."""
    results.ensure_open(db, "Discarding files")
    application, scholarship = load_request(db, application_id)
    column = document_column(scholarship, field)
    row = documents.find_documents(db, scholarship)
    stored = getattr(row, column) if row else None
    if not stored:
        raise HTTPException(status_code=400, detail="This document is not on file")
    path = documents.disk_path(stored)
    if path.is_file():
        path.unlink()
    setattr(row, column, None)
    db.commit()
    return ok(request_detail(db, application, scholarship))


# ---------- Chatbot questions and answers ----------
class FaqInput(BaseModel):
    answer: str = Field(min_length=5, max_length=1000)
    questions: list[str] = Field(min_length=1, max_length=15)

    @field_validator("questions")
    @classmethod
    def clean_questions(cls, value: list[str]) -> list[str]:
        cleaned = [q.strip() for q in value if q.strip()]
        if not cleaned:
            raise ValueError("add at least one question")
        for q in cleaned:
            if len(q) < 3 or len(q) > 200:
                raise ValueError("each question must be 3 to 200 characters")
        return cleaned


def faq_out(row: ChatbotFaq) -> dict:
    return {
        "faq_id": row.faq_id,
        "answer": row.answer,
        "questions": chatbot.split_questions(row.questions),
        "created_by": row.created_by,
        "updated_at": row.updated_at.isoformat(),
    }


@router.get("/faqs")
def list_faqs(_: dict = Depends(require_admin), db: Session = Depends(get_db)):
    builtin = chatbot.read_builtin()["faqs"]
    added = db.query(ChatbotFaq).order_by(ChatbotFaq.faq_id.desc()).all()
    return ok({
        "added": [faq_out(r) for r in added],
        "builtin": [{"answer": f["answer"], "questions": f["questions"]} for f in builtin],
    })


@router.post("/faqs", status_code=201)
def add_faq(payload: FaqInput, admin: dict = Depends(require_admin), db: Session = Depends(get_db)):
    row = ChatbotFaq(
        answer=payload.answer.strip(),
        questions="\n".join(payload.questions),
        created_by=admin["email"],
        updated_at=datetime.now(),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return ok(faq_out(row))


@router.put("/faqs/{faq_id}")
def edit_faq(faq_id: int, payload: FaqInput, _: dict = Depends(require_admin), db: Session = Depends(get_db)):
    row = db.get(ChatbotFaq, faq_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Question not found")
    row.answer = payload.answer.strip()
    row.questions = "\n".join(payload.questions)
    row.updated_at = datetime.now()   # changes the chatbot's version -> it reloads
    db.commit()
    return ok(faq_out(row))


@router.delete("/faqs/{faq_id}")
def delete_faq(faq_id: int, _: dict = Depends(require_admin), db: Session = Depends(get_db)):
    row = db.get(ChatbotFaq, faq_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Question not found")
    db.delete(row)
    db.commit()
    return ok({"deleted": faq_id})
