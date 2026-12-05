from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, contains_eager, joinedload

from app.database import get_db
from app.deps import require_roles
from app.models import Company, EmploymentType, User, UserRole, Vacancy, VacancyStatus
from app.schemas_jobs import (
    VacancyCreate,
    VacancyFilters,
    VacancyOut,
    VacancyPage,
    VacancyUpdate,
    validate_vacancy_rules,
)
from app.security import decode_access_token

router = APIRouter(prefix="/vacancies", tags=["Vakansiyalar"])

# Roʻyxat va tafsilotlar hamma uchun ochiq; token boʻlsa, foydalanuvchini aniqlaymiz
oauth2_optional = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


def get_optional_user(
    token: str | None = Depends(oauth2_optional),
    db: Session = Depends(get_db),
) -> User | None:
    if not token:
        return None
    payload = decode_access_token(token)
    if payload is None:
        return None
    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        return None
    user = db.get(User, user_id)
    if user is None or not user.is_active:
        return None
    return user


def like_escape(value: str) -> str:
    """LIKE maxsus belgilarini (%, _) oddiy belgi qiladi."""
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def get_own_vacancy(db: Session, vacancy_id: int, user: User) -> Vacancy:
    """Ish beruvchining oʻz vakansiyasi. Boshqaniki boʻlsa ham 404 (mavjudligi sezdirilmaydi)."""
    vacancy = db.scalar(
        select(Vacancy)
        .join(Vacancy.company)
        .options(contains_eager(Vacancy.company))
        .where(Vacancy.id == vacancy_id, Company.owner_id == user.id)
    )
    if vacancy is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vakansiya topilmadi")
    return vacancy


# ---------- Hamma uchun ochiq ----------
@router.get("", response_model=VacancyPage)
def list_vacancies(
    q: str | None = Query(default=None, max_length=100, description="Lavozim, tavsif yoki kompaniya nomi"),
    city: str | None = Query(default=None, max_length=100),
    industry: str | None = Query(default=None, max_length=100),
    is_remote: bool | None = None,
    employment_type: EmploymentType | None = None,
    salary_from: int | None = Query(default=None, ge=0, description="Maosh shu summadan kam boʻlmagan vakansiyalar"),
    sort: Literal["newest", "oldest", "salary_desc", "salary_asc"] = "newest",
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    conditions = [Vacancy.status == VacancyStatus.active, Vacancy.is_blocked.is_(False)]

    if q and q.strip():
        pattern = f"%{like_escape(q.strip())}%"
        conditions.append(
            or_(
                Vacancy.title.ilike(pattern, escape="\\"),
                Vacancy.description.ilike(pattern, escape="\\"),
                Company.name.ilike(pattern, escape="\\"),
            )
        )
    if city:
        conditions.append(Vacancy.city == city)
    if industry:
        conditions.append(Vacancy.industry == industry)
    if is_remote is not None:
        conditions.append(Vacancy.is_remote.is_(is_remote))
    if employment_type is not None:
        conditions.append(Vacancy.employment_type == employment_type)

    # Maosh oraligʻi boʻlsa yuqori chegarasi, aks holda mavjud qiymati solishtiriladi
    salary_expr = func.coalesce(Vacancy.salary_max, Vacancy.salary_min)
    if salary_from is not None:
        conditions.append(salary_expr >= salary_from)

    if sort == "oldest":
        order = [Vacancy.created_at.asc(), Vacancy.id.asc()]
    elif sort == "salary_desc":
        order = [salary_expr.desc().nulls_last(), Vacancy.id.desc()]
    elif sort == "salary_asc":
        order = [salary_expr.asc().nulls_last(), Vacancy.id.desc()]
    else:
        order = [Vacancy.created_at.desc(), Vacancy.id.desc()]

    total = db.scalar(
        select(func.count(Vacancy.id)).join(Company, Vacancy.company_id == Company.id).where(*conditions)
    )
    items = db.scalars(
        select(Vacancy)
        .join(Vacancy.company)
        .options(contains_eager(Vacancy.company))
        .where(*conditions)
        .order_by(*order)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    return VacancyPage(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size,
    )


@router.get("/filters", response_model=VacancyFilters)
def vacancy_filters(db: Session = Depends(get_db)):
    """Faol vakansiyalardagi shaharlar va sohalar (frontend dagi tanlov roʻyxatlari uchun)."""
    active = [Vacancy.status == VacancyStatus.active, Vacancy.is_blocked.is_(False)]
    cities = db.scalars(
        select(Vacancy.city).where(*active, Vacancy.city.is_not(None)).distinct().order_by(Vacancy.city)
    ).all()
    industries = db.scalars(select(Vacancy.industry).where(*active).distinct().order_by(Vacancy.industry)).all()
    return VacancyFilters(cities=cities, industries=industries)


# ---------- Ish beruvchi ----------
@router.get("/mine", response_model=list[VacancyOut])
def my_vacancies(
    status_filter: VacancyStatus | None = Query(default=None, alias="status"),
    user: User = Depends(require_roles(UserRole.employer)),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Vacancy)
        .join(Vacancy.company)
        .options(contains_eager(Vacancy.company))
        .where(Company.owner_id == user.id)
        .order_by(Vacancy.created_at.desc(), Vacancy.id.desc())
    )
    if status_filter is not None:
        stmt = stmt.where(Vacancy.status == status_filter)
    return db.scalars(stmt).all()


@router.post("", response_model=VacancyOut, status_code=status.HTTP_201_CREATED)
def create_vacancy(
    data: VacancyCreate,
    user: User = Depends(require_roles(UserRole.employer)),
    db: Session = Depends(get_db),
):
    company = db.scalar(select(Company).where(Company.owner_id == user.id))
    if company is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Avval kompaniya profilini toʻldiring (PUT /companies/me)",
        )
    vacancy = Vacancy(company_id=company.id, **data.model_dump())
    db.add(vacancy)
    db.commit()
    db.refresh(vacancy)
    return vacancy


@router.patch("/{vacancy_id}", response_model=VacancyOut)
def update_vacancy(
    vacancy_id: int,
    data: VacancyUpdate,
    user: User = Depends(require_roles(UserRole.employer)),
    db: Session = Depends(get_db),
):
    vacancy = get_own_vacancy(db, vacancy_id, user)
    changes = data.model_dump(exclude_unset=True)

    # Yakuniy holat (mavjud + oʻzgarishlar) qoidalarga mos boʻlishi shart
    merged = {
        "city": vacancy.city,
        "is_remote": vacancy.is_remote,
        "salary_min": vacancy.salary_min,
        "salary_max": vacancy.salary_max,
        **{k: v for k, v in changes.items() if k in ("city", "is_remote", "salary_min", "salary_max")},
    }
    try:
        validate_vacancy_rules(**merged)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))

    for key, value in changes.items():
        setattr(vacancy, key, value)
    db.commit()
    db.refresh(vacancy)
    return vacancy


@router.post("/{vacancy_id}/close", response_model=VacancyOut)
def close_vacancy(
    vacancy_id: int,
    user: User = Depends(require_roles(UserRole.employer)),
    db: Session = Depends(get_db),
):
    vacancy = get_own_vacancy(db, vacancy_id, user)
    vacancy.status = VacancyStatus.closed
    db.commit()
    db.refresh(vacancy)
    return vacancy


@router.post("/{vacancy_id}/reopen", response_model=VacancyOut)
def reopen_vacancy(
    vacancy_id: int,
    user: User = Depends(require_roles(UserRole.employer)),
    db: Session = Depends(get_db),
):
    vacancy = get_own_vacancy(db, vacancy_id, user)
    if vacancy.is_blocked:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Vakansiya admin tomonidan bloklangan")
    vacancy.status = VacancyStatus.active
    db.commit()
    db.refresh(vacancy)
    return vacancy


# ---------- Tafsilot (marshrut oxirida, chunki /{vacancy_id} boshqa yoʻllarni "yutib" yubormasin) ----------
@router.get("/{vacancy_id}", response_model=VacancyOut)
def get_vacancy(
    vacancy_id: int,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    vacancy = db.scalar(
        select(Vacancy).options(joinedload(Vacancy.company)).where(Vacancy.id == vacancy_id)
    )
    visible = False
    if vacancy is not None:
        if vacancy.status == VacancyStatus.active and not vacancy.is_blocked:
            visible = True
        elif user is not None and (user.role == UserRole.admin or vacancy.company.owner_id == user.id):
            visible = True
    if not visible:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vakansiya topilmadi")
    return vacancy