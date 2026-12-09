# SQLAlchemy ORM models mapping to the PostgreSQL scholarship schema.
from sqlalchemy import Column, Date, DateTime, ForeignKey, Numeric, SmallInteger, String, Text, text

from app.database import Base


class UniversityStudent(Base):
    __tablename__ = "university_students"

    roll_no = Column(String(20), primary_key=True)
    full_name = Column(String(100), nullable=False)
    father_name = Column(String(100), nullable=False)
    dob = Column(Date, nullable=False)
    gender = Column(String(10), nullable=False)
    university_email = Column(String(150), nullable=False, unique=True)
    phone_number = Column(String(20))
    department = Column(String(100), nullable=False)
    degree_program = Column(String(100), nullable=False)
    current_semester = Column(SmallInteger)
    cgpa = Column(Numeric(3, 2))
    enrollment_year = Column(SmallInteger)


class StudentLogin(Base):
    __tablename__ = "student_login"

    student_email = Column(String(150), primary_key=True)
    roll_no = Column(String(20), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"))


class AdminLogin(Base):
    __tablename__ = "admin_login"

    admin_email = Column(String(150), primary_key=True)
    password_hash = Column(String(255), nullable=False)


class Scholarship(Base):
    __tablename__ = "scholarships"

    scholarship_id = Column(String(15), primary_key=True,
                            server_default=text("next_short_id('SCH', 'scholarship_seq')"))
    roll_no = Column(String(20), ForeignKey("student_login.roll_no"), nullable=False, unique=True)
    full_name = Column(String(100), nullable=False)
    father_name = Column(String(100), nullable=False)
    dob = Column(Date, nullable=False)
    gender = Column(String(10), nullable=False)
    university_email = Column(String(150), nullable=False)
    phone_number = Column(Text)
    department = Column(String(100), nullable=False)
    degree_program = Column(String(100), nullable=False)
    current_semester = Column(SmallInteger)
    cgpa = Column(Numeric(3, 2))
    enrollment_year = Column(SmallInteger)
    address = Column(Text, nullable=False)
    scholarship_type = Column(String(20), nullable=False)


class Application(Base):
    __tablename__ = "application"

    application_id = Column(String(15), primary_key=True,
                            server_default=text("next_short_id('APP', 'application_seq')"))
    scholarship_id = Column(String(15), ForeignKey("scholarships.scholarship_id"),
                            nullable=False, unique=True)
    status = Column(String(20), nullable=False, server_default=text("'pending'"))
    submitted_at = Column(DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"))


class MeritBasedScholarship(Base):
    __tablename__ = "merit_based_scholarship"

    merit_based_id = Column(String(15), primary_key=True,
                            server_default=text("next_short_id('MER', 'merit_seq')"))
    scholarship_id = Column(String(15), ForeignKey("scholarships.scholarship_id"),
                            nullable=False, unique=True)
    id_file_path = Column(Text, nullable=False)
    transcript_file_path = Column(Text, nullable=False)
    domicile_image_file_path = Column(Text, nullable=False)
    photo_file_path = Column(Text, nullable=False)
    intermediate_result_file_path = Column(Text, nullable=False)


class NeedBasedScholarship(Base):
    __tablename__ = "need_based_scholarship"

    need_based_id = Column(String(15), primary_key=True,
                           server_default=text("next_short_id('NED', 'need_seq')"))
    scholarship_id = Column(String(15), ForeignKey("scholarships.scholarship_id"),
                            nullable=False, unique=True)
    id_file_path = Column(Text, nullable=False)
    financial_assistance_file_path = Column(Text, nullable=False)
    domicile_image_file_path = Column(Text, nullable=False)
    transcript_file_path = Column(Text, nullable=False)
    bank_statement_file_path = Column(Text, nullable=False)
    photo_file_path = Column(Text, nullable=False)
