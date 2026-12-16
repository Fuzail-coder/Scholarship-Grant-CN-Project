"""
Document uploads (Phase 2).

Each scholarship type has its own document table that keeps only file paths.
The files themselves are saved on the backend server (VM2) under UPLOAD_DIR,
in one folder per student:  <UPLOAD_DIR>/<roll_no>/<field>.<ext>

The frontend sends every file in one multipart/form-data request. The browser
never sees the files' location on the server.
"""
import os
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_student
from app.models import Application, MeritBasedScholarship, NeedBasedScholarship, Scholarship, StudentLogin
from app.responses import ok

router = APIRouter(prefix="/scholarships/me/documents", tags=["documents"])

# Where files are stored. Relative paths are taken from the CN_Project folder.
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads"))
if not UPLOAD_DIR.is_absolute():
    UPLOAD_DIR = BASE_DIR / UPLOAD_DIR

MAX_FILE_BYTES = 5 * 1024 * 1024          # 5 MB per file
ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}

# field name sent by the frontend -> (database column, file name on disk)
MERIT_FIELDS = {
    "id_card":             ("id_file_path",                  "id_card"),
    "transcript":          ("transcript_file_path",          "transcript"),
    "domicile":            ("domicile_image_file_path",      "domicile"),
    "photo":               ("photo_file_path",               "photo"),
    "intermediate_result": ("intermediate_result_file_path", "intermediate_result"),
}
NEED_FIELDS = {
    "id_card":              ("id_file_path",                   "id_card"),
    "financial_assistance": ("financial_assistance_file_path", "financial_assistance_form"),
    "domicile":             ("domicile_image_file_path",       "domicile"),
    "transcript":           ("transcript_file_path",           "transcript"),
    "bank_statement":       ("bank_statement_file_path",       "bank_statement"),
    "photo":                ("photo_file_path",                "photo"),
}


def fields_for(scholarship_type: str) -> dict:
    return MERIT_FIELDS if scholarship_type == "merit_based" else NEED_FIELDS


def table_for(scholarship_type: str):
    return MeritBasedScholarship if scholarship_type == "merit_based" else NeedBasedScholarship


def my_scholarship(db: Session, email: str) -> Scholarship:
    login = db.get(StudentLogin, email)
    scholarship = (
        db.query(Scholarship).filter(Scholarship.roll_no == login.roll_no).first()
        if login else None
    )
    if scholarship is None:
        raise HTTPException(status_code=404, detail="Apply first, then upload documents")
    return scholarship


def disk_path(stored: str) -> Path:
    """Database path 'uploads/<roll_no>/<file>' -> the real file under UPLOAD_DIR."""
    parts = Path(stored).parts
    return UPLOAD_DIR / parts[-2] / parts[-1]


def find_documents(db: Session, scholarship: Scholarship):
    table = table_for(scholarship.scholarship_type)
    return db.query(table).filter(table.scholarship_id == scholarship.scholarship_id).first()


def documents_status(db: Session, scholarship: Scholarship) -> dict:
    """Which documents are needed, which are on file and which are missing (no server paths).

    A path is NULL when an admin discarded that file: the student must upload it again.
    """
    fields = fields_for(scholarship.scholarship_type)
    row = find_documents(db, scholarship)
    files = {
        field: (Path(getattr(row, column)).name if row and getattr(row, column) else None)
        for field, (column, _) in fields.items()
    }
    missing = [field for field, name in files.items() if name is None]
    return {
        "scholarship_type": scholarship.scholarship_type,
        "required": list(fields.keys()),
        "uploaded": not missing,          # every document is on file
        "missing": missing,
        "files": files,
    }


def application_status(db: Session, scholarship: Scholarship) -> str | None:
    application = (
        db.query(Application).filter(Application.scholarship_id == scholarship.scholarship_id).first()
    )
    return application.status if application else None


@router.get("")
def get_my_documents(user: dict = Depends(require_student), db: Session = Depends(get_db)):
    return ok(documents_status(db, my_scholarship(db, user["email"])))


@router.post("", status_code=201)
async def upload_my_documents(
    request: Request,
    user: dict = Depends(require_student),
    db: Session = Depends(get_db),
):
    from app.results import ensure_open   # here, to avoid a circular import
    ensure_open(db, "Uploading")

    scholarship = my_scholarship(db, user["email"])
    if application_status(db, scholarship) == "cancelled":
        raise HTTPException(status_code=400, detail="This application was cancelled")

    fields = fields_for(scholarship.scholarship_type)
    row = find_documents(db, scholarship)
    if row is None:
        needed = list(fields)                     # first upload: every document
    else:
        # Later upload: only the documents an admin discarded.
        needed = [f for f, (column, _) in fields.items() if not getattr(row, column)]
        if not needed:
            raise HTTPException(status_code=400, detail="Documents have already been uploaded")

    form = await request.form()

    # 1. Check every file before saving anything.
    checked = {}
    for field in needed:
        upload = form.get(field)
        if upload is None or isinstance(upload, str) or not upload.filename:
            raise HTTPException(status_code=400, detail=f"{field}: file is required")
        ext = Path(upload.filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"{field}: only PDF, JPG or PNG files are allowed")
        content = await upload.read(MAX_FILE_BYTES + 1)
        if len(content) > MAX_FILE_BYTES:
            raise HTTPException(status_code=400, detail=f"{field}: file is larger than 5 MB")
        if not content:
            raise HTTPException(status_code=400, detail=f"{field}: file is empty")
        checked[field] = (ext, content)

    # 2. Save the files in the student's own folder. The name on disk is fixed by
    #    the server, so a crafted file name cannot write outside this folder.
    folder = UPLOAD_DIR / scholarship.roll_no
    folder.mkdir(parents=True, exist_ok=True)
    columns = {}
    for field, (ext, content) in checked.items():
        column, file_stem = fields[field]
        for old in folder.glob(f"{file_stem}.*"):   # a re-upload may change pdf -> jpg
            old.unlink()
        path = folder / f"{file_stem}{ext}"
        path.write_bytes(content)
        columns[column] = f"uploads/{scholarship.roll_no}/{path.name}"

    # 3. Store only the paths in the type's document table.
    if row is None:
        table = table_for(scholarship.scholarship_type)
        db.add(table(scholarship_id=scholarship.scholarship_id, **columns))
    else:
        for column, value in columns.items():
            setattr(row, column, value)
    db.commit()
    return ok(documents_status(db, scholarship))
