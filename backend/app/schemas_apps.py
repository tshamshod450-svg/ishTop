from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import ApplicationStatus, UserRole, VacancyStatus
from app.schemas_jobs import CleanModel, CompanyShort, ResumeOut


# ---------- Ariza ----------
class ApplicationCreate(CleanModel):
    vacancy_id: int
    message: str | None = Field(default=None, max_length=2000)


class StatusUpdate(BaseModel):
    status: ApplicationStatus


class VacancyBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    city: str | None
    is_remote: bool
    status: VacancyStatus
    company: CompanyShort


class MyApplicationOut(BaseModel):
    """Ish izlovchi o'z arizalarini shunday ko'radi."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    message: str | None
    status: ApplicationStatus
    created_at: datetime
    updated_at: datetime
    vacancy: VacancyBrief


class SeekerBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    resume: ResumeOut | None


class IncomingApplicationOut(BaseModel):
    """Ish beruvchi o'z vakansiyasiga kelgan arizani shunday ko'radi."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    vacancy_id: int
    message: str | None
    status: ApplicationStatus
    created_at: datetime
    updated_at: datetime
    seeker: SeekerBrief


# ---------- Bildirishnoma ----------
class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int | None
    message: str
    is_read: bool
    created_at: datetime


class NotificationPage(BaseModel):
    items: list[NotificationOut]
    unread_count: int


# ---------- Admin ----------
class AdminUserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime


class AdminUserPage(BaseModel):
    items: list[AdminUserOut]
    total: int
    page: int
    page_size: int
    pages: int


class StatsOut(BaseModel):
    users_total: int
    seekers: int
    employers: int
    admins: int
    vacancies_total: int
    vacancies_active: int
    vacancies_closed: int
    vacancies_blocked: int
    applications_total: int
    applications_new: int
    applications_in_review: int
    applications_accepted: int
    applications_rejected: int