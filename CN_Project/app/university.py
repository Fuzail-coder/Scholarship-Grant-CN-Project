"""
The university data is a separate system. The scholarship backend only reaches it
through these two functions. For now they read the local university_students
table. To use a real university API later, only the bodies of these functions
change (for example an HTTP request), and nothing else in the project.
"""
from sqlalchemy.orm import Session

from app.models import UniversityStudent


def find_by_email(db: Session, email: str) -> UniversityStudent | None:
    return (
        db.query(UniversityStudent)
        .filter(UniversityStudent.university_email == email)
        .first()
    )


def find_by_roll_no(db: Session, roll_no: str) -> UniversityStudent | None:
    return db.get(UniversityStudent, roll_no)
