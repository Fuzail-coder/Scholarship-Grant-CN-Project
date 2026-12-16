"""
Deadline, number of scholarships and automatic results (Phase 2).

Rules
  * Before the deadline a request is "pending" (shown as Submitted) or "cancelled"
    (an admin cancelled it, e.g. wrong credentials or documents).
  * When the deadline passes, results are worked out once, automatically:
      - merit based: ranked by CGPA, highest first
      - need based : ranked by monthly family income, lowest first
      - ties: the earlier submission wins
      - the top N of each type (N = seats set by the admin) are "approved",
        every other request is "rejected"
      - a request without all its documents cannot win a seat ("rejected")
      - cancelled requests stay cancelled
  * There is no timer on the server: the first request that arrives after the
    deadline (any page that shows statuses) triggers the calculation. A row lock
    makes sure only one worker does it.
"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app import documents
from app.database import get_db
from app.deps import require_admin
from app.models import Application, PortalSettings, Scholarship
from app.responses import ok

router = APIRouter(tags=["settings"])

TYPES = ("merit_based", "need_based")


# ---------- Settings ----------
def get_settings(db: Session) -> PortalSettings:
    settings = db.get(PortalSettings, 1)
    if settings is None:
        raise HTTPException(status_code=500, detail="Portal settings missing: run phase2_results_migration.sql")
    return settings


def now() -> datetime:
    return datetime.now(timezone.utc)


def deadline_passed(settings: PortalSettings) -> bool:
    return now() >= settings.application_deadline


def ensure_open(db: Session, action: str = "This") -> None:
    """Stops changes once the deadline has passed (results are final)."""
    if deadline_passed(get_settings(db)):
        raise HTTPException(status_code=400, detail=f"{action} is closed: the application deadline has passed")


def settings_out(settings: PortalSettings) -> dict:
    return {
        "application_deadline": settings.application_deadline.isoformat(),
        "merit_seats": settings.merit_seats,
        "need_seats": settings.need_seats,
        "deadline_passed": deadline_passed(settings),
        "results_published_at": settings.results_published_at.isoformat() if settings.results_published_at else None,
    }


# ---------- Ranking ----------
def ranking(db: Session, scholarship_type: str) -> list:
    """Every non-cancelled request of one type, best first.

    Returns dicts: application, scholarship, complete (all documents on file), rank (None if not eligible).
    """
    rows = (
        db.query(Application, Scholarship)
        .join(Scholarship, Application.scholarship_id == Scholarship.scholarship_id)
        .filter(Scholarship.scholarship_type == scholarship_type, Application.status != "cancelled")
        .all()
    )
    items = []
    for application, scholarship in rows:
        complete = documents.documents_status(db, scholarship)["uploaded"]
        if scholarship_type == "need_based" and scholarship.family_income is None:
            complete = False          # cannot be ranked without an income
        items.append({"application": application, "scholarship": scholarship, "complete": complete})

    def key(item):
        s, a = item["scholarship"], item["application"]
        if scholarship_type == "merit_based":
            return (-(float(s.cgpa) if s.cgpa is not None else 0.0), a.submitted_at)
        return (s.family_income, a.submitted_at)

    eligible = sorted((i for i in items if i["complete"]), key=key)
    for position, item in enumerate(eligible, start=1):
        item["rank"] = position
    others = [dict(i, rank=None) for i in items if not i["complete"]]
    return eligible + others


def ranks_by_application(db: Session) -> dict:
    """application_id -> rank (or None), for the admin views."""
    out = {}
    for t in TYPES:
        for item in ranking(db, t):
            out[item["application"].application_id] = item["rank"]
    return out


def compute_results(db: Session, settings: PortalSettings) -> None:
    seats = {"merit_based": settings.merit_seats, "need_based": settings.need_seats}
    for t in TYPES:
        for item in ranking(db, t):
            won = item["rank"] is not None and item["rank"] <= seats[t]
            item["application"].status = "approved" if won else "rejected"
    settings.results_published_at = now()


def reset_results(db: Session, settings: PortalSettings) -> None:
    """Deadline moved back into the future: everything not cancelled is pending again."""
    db.query(Application).filter(Application.status != "cancelled").update(
        {Application.status: "pending"}, synchronize_session=False
    )
    settings.results_published_at = None


def finalize_if_due(db: Session) -> None:
    """Call before showing statuses. Works out the results once, right after the deadline."""
    settings = get_settings(db)
    if settings.results_published_at is not None or not deadline_passed(settings):
        return
    # Lock the settings row so two workers never compute at the same time.
    settings = db.query(PortalSettings).filter(PortalSettings.id == 1).with_for_update().one()
    if settings.results_published_at is None and deadline_passed(settings):
        compute_results(db, settings)
    db.commit()


# ---------- Routes ----------
@router.get("/settings")
def public_settings(db: Session = Depends(get_db)):
    """Public: the home page countdown and the number of scholarships."""
    finalize_if_due(db)
    return ok(settings_out(get_settings(db)))


class SettingsInput(BaseModel):
    application_deadline: datetime          # ISO 8601 with a time zone, e.g. 2027-01-31T18:59:00Z
    merit_seats: int = Field(ge=0, le=10000)
    need_seats: int = Field(ge=0, le=10000)


@router.put("/admin/settings")
def update_settings(payload: SettingsInput, _: dict = Depends(require_admin), db: Session = Depends(get_db)):
    deadline = payload.application_deadline
    if deadline.tzinfo is None:
        raise HTTPException(status_code=400, detail="application_deadline needs a time zone")

    settings = db.query(PortalSettings).filter(PortalSettings.id == 1).with_for_update().one()
    settings.application_deadline = deadline
    settings.merit_seats = payload.merit_seats
    settings.need_seats = payload.need_seats

    if deadline_passed(settings):
        compute_results(db, settings)        # new seats or a past deadline -> (re)calculate now
    elif settings.results_published_at is not None:
        reset_results(db, settings)          # deadline extended -> results withdrawn
    db.commit()
    return ok(settings_out(settings))
