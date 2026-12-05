from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, contains_eager

from app.database import get_db
from app.deps import require_roles
from app.models import Application, ApplicationStatus, User, UserRole, Vacancy, VacancyStatus
from app.schemas_apps import AdminUserOut, AdminUserPage, StatsOut
from app.schemas_jobs import VacancyOut, VacancyPage
from app.routers.vacancies import like_escape

router = APIRouter(prefix="/admin", tags=["Admin"])

admin_only = require_roles(UserRole.admin)


def _target_user(db: Session, user_id: int, admin: User) -> User:
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Foydalanuvchi topilmadi")
    if target.id == admin.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Oʻzingizga bu amalni bajara olmaysiz")
    if target.role == UserRole.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Boshqa adminga bu amalni bajarib boʻlmaydi")
    return target


# ---------- Statistika ----------
@router.get("/stats", response_model=StatsOut)
def stats(_: User = Depends(admin_only), db: Session = Depends(get_db)):
    def count(stmt) -> int:
        return db.scalar(stmt) or 0

    def users(role: UserRole | None = None) -> int:
        stmt = select(func.count(User.id))
        if role is not None:
            stmt = stmt.where(User.role == role)
        return count(stmt)

    def vacancies(*conds) -> int:
        return count(select(func.count(Vacancy.id)).where(*conds))

    def applications(st: ApplicationStatus | None = None) -> int:
        stmt = select(func.count(Application.id))
        if st is not None:
            stmt = stmt.where(Application.status == st)
        return count(stmt)

    return StatsOut(
        users_total=users(),
        seekers=users(UserRole.seeker),
        employers=users(UserRole.employer),
        admins=users(UserRole.admin),
        vacancies_total=vacancies(),
        vacancies_active=vacancies(Vacancy.status == VacancyStatus.active, Vacancy.is_blocked.is_(False)),
        vacancies_closed=vacancies(Vacancy.status == VacancyStatus.closed),
        vacancies_blocked=vacancies(Vacancy.is_blocked.is_(True)),
        applications_total=applications(),
        applications_new=applications(ApplicationStatus.new),
        applications_in_review=applications(ApplicationStatus.in_review),
        applications_accepted=applications(ApplicationStatus.accepted),
        applications_rejected=applications(ApplicationStatus.rejected),
    )


# ---------- Foydalanuvchilar ----------
@router.get("/users", response_model=AdminUserPage)
def list_users(
    q: str | None = Query(default=None, max_length=100, description="Email yoki ism"),
    role: UserRole | None = None,
    is_active: bool | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    _: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    conditions = []
    if q and q.strip():
        pattern = f"%{like_escape(q.strip())}%"
        conditions.append(or_(User.email.ilike(pattern, escape="\\"), User.full_name.ilike(pattern, escape="\\")))
    if role is not None:
        conditions.append(User.role == role)
    if is_active is not None:
        conditions.append(User.is_active.is_(is_active))

    total = db.scalar(select(func.count(User.id)).where(*conditions)) or 0
    items = db.scalars(
        select(User).where(*conditions).order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()
    return AdminUserPage(
        items=items, total=total, page=page, page_size=page_size, pages=(total + page_size - 1) // page_size
    )


@router.post("/users/{user_id}/block", response_model=AdminUserOut)
def block_user(user_id: int, admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    target = _target_user(db, user_id, admin)
    target.is_active = False
    db.commit()
    db.refresh(target)
    return target


@router.post("/users/{user_id}/unblock", response_model=AdminUserOut)
def unblock_user(user_id: int, admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    target = _target_user(db, user_id, admin)
    target.is_active = True
    db.commit()
    db.refresh(target)
    return target


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    target = _target_user(db, user_id, admin)
    db.delete(target)
    db.commit()


# ---------- Vakansiyalar moderatsiyasi ----------
@router.get("/vacancies", response_model=VacancyPage)
def list_all_vacancies(
    blocked: bool | None = None,
    status_filter: VacancyStatus | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    _: User = Depends(admin_only),
    db: Session = Depends(get_db),
):
    conditions = []
    if blocked is not None:
        conditions.append(Vacancy.is_blocked.is_(blocked))
    if status_filter is not None:
        conditions.append(Vacancy.status == status_filter)

    total = db.scalar(select(func.count(Vacancy.id)).where(*conditions)) or 0
    items = db.scalars(
        select(Vacancy)
        .join(Vacancy.company)
        .options(contains_eager(Vacancy.company))
        .where(*conditions)
        .order_by(Vacancy.created_at.desc(), Vacancy.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return VacancyPage(
        items=items, total=total, page=page, page_size=page_size, pages=(total + page_size - 1) // page_size
    )


def _vacancy_or_404(db: Session, vacancy_id: int) -> Vacancy:
    vacancy = db.scalar(
        select(Vacancy).join(Vacancy.company).options(contains_eager(Vacancy.company)).where(Vacancy.id == vacancy_id)
    )
    if vacancy is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vakansiya topilmadi")
    return vacancy


@router.post("/vacancies/{vacancy_id}/block", response_model=VacancyOut)
def block_vacancy(vacancy_id: int, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    vacancy = _vacancy_or_404(db, vacancy_id)
    vacancy.is_blocked = True
    db.commit()
    db.refresh(vacancy)
    return vacancy


@router.post("/vacancies/{vacancy_id}/unblock", response_model=VacancyOut)
def unblock_vacancy(vacancy_id: int, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    vacancy = _vacancy_or_404(db, vacancy_id)
    vacancy.is_blocked = False
    db.commit()
    db.refresh(vacancy)
    return vacancy


@router.delete("/vacancies/{vacancy_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vacancy(vacancy_id: int, _: User = Depends(admin_only), db: Session = Depends(get_db)):
    vacancy = _vacancy_or_404(db, vacancy_id)
    db.delete(vacancy)
    db.commit()