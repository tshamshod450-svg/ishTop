import enum
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# ---------- Enum lar ----------
class UserRole(str, enum.Enum):
    seeker = "seeker"
    employer = "employer"
    admin = "admin"


class EmploymentType(str, enum.Enum):
    full_time = "full_time"
    part_time = "part_time"
    contract = "contract"
    internship = "internship"


class VacancyStatus(str, enum.Enum):
    active = "active"
    closed = "closed"


class ApplicationStatus(str, enum.Enum):
    new = "new"
    in_review = "in_review"
    accepted = "accepted"
    rejected = "rejected"


def enum_type(enum_cls: type[enum.Enum]) -> Enum:
    """Enum ni bazada oddiy VARCHAR sifatida saqlaydi (migratsiyalar oson boʻladi)."""
    return Enum(
        enum_cls,
        native_enum=False,
        length=20,
        values_callable=lambda e: [m.value for m in e],
    )


def created_at_column() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), server_default=func.now())


def updated_at_column() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


# ---------- Modellar ----------
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(150))
    role: Mapped[UserRole] = mapped_column(enum_type(UserRole), index=True, default=UserRole.seeker)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())
    created_at: Mapped[datetime] = created_at_column()

    resume: Mapped["Resume | None"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan", passive_deletes=True
    )
    company: Mapped["Company | None"] = relationship(
        back_populates="owner", uselist=False, cascade="all, delete-orphan", passive_deletes=True
    )
    applications: Mapped[list["Application"]] = relationship(
        back_populates="seeker", cascade="all, delete-orphan", passive_deletes=True
    )
    notifications: Mapped[list["Notification"]] = relationship(
        back_populates="user", cascade="all, delete-orphan", passive_deletes=True
    )


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    full_name: Mapped[str] = mapped_column(String(150))
    city: Mapped[str] = mapped_column(String(100), index=True)
    industry: Mapped[str] = mapped_column(String(100), index=True)
    experience_years: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    experience: Mapped[str | None] = mapped_column(Text)  # tajriba tavsifi
    skills: Mapped[str | None] = mapped_column(Text)  # vergul bilan ajratilgan koʻnikmalar
    about: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    user: Mapped["User"] = relationship(back_populates="resume")


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    city: Mapped[str | None] = mapped_column(String(100))
    industry: Mapped[str | None] = mapped_column(String(100))
    website: Mapped[str | None] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = created_at_column()

    owner: Mapped["User"] = relationship(back_populates="company")
    vacancies: Mapped[list["Vacancy"]] = relationship(
        back_populates="company", cascade="all, delete-orphan", passive_deletes=True
    )


class Vacancy(Base):
    __tablename__ = "vacancies"
    __table_args__ = (
        CheckConstraint(
            "salary_min IS NULL OR salary_max IS NULL OR salary_min <= salary_max",
            name="ck_vacancies_salary_range",
        ),
        # Roʻyxatni "faol, eng yangilari birinchi" tartibda tez olish uchun
        Index("ix_vacancies_status_created_at", "status", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200))
    city: Mapped[str | None] = mapped_column(String(100), index=True)
    is_remote: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    industry: Mapped[str] = mapped_column(String(100), index=True)
    salary_min: Mapped[int | None] = mapped_column(Integer)
    salary_max: Mapped[int | None] = mapped_column(Integer)
    employment_type: Mapped[EmploymentType] = mapped_column(
        enum_type(EmploymentType), default=EmploymentType.full_time
    )
    description: Mapped[str] = mapped_column(Text)
    status: Mapped[VacancyStatus] = mapped_column(
        enum_type(VacancyStatus), index=True, default=VacancyStatus.active
    )
    is_blocked: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")  # admin moderatsiyasi
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    company: Mapped["Company"] = relationship(back_populates="vacancies")
    applications: Mapped[list["Application"]] = relationship(
        back_populates="vacancy", cascade="all, delete-orphan", passive_deletes=True
    )


class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (
        # Bitta vakansiyaga bitta ariza
        UniqueConstraint("vacancy_id", "seeker_id", name="uq_applications_vacancy_seeker"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    vacancy_id: Mapped[int] = mapped_column(ForeignKey("vacancies.id", ondelete="CASCADE"), index=True)
    seeker_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    message: Mapped[str | None] = mapped_column(Text)
    status: Mapped[ApplicationStatus] = mapped_column(
        enum_type(ApplicationStatus), index=True, default=ApplicationStatus.new
    )
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    vacancy: Mapped["Vacancy"] = relationship(back_populates="applications")
    seeker: Mapped["User"] = relationship(back_populates="applications")


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    application_id: Mapped[int | None] = mapped_column(ForeignKey("applications.id", ondelete="SET NULL"))
    message: Mapped[str] = mapped_column(String(500))
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    created_at: Mapped[datetime] = created_at_column()

    user: Mapped["User"] = relationship(back_populates="notifications")