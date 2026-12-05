from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.deps import require_roles
from app.models import (
    Application,
    ApplicationStatus,
    Company,
    Notification,
    Resume,
    User,
    UserRole,
    Vacancy,
    VacancyStatus,
)
from app.schemas_apps import (
    ApplicationCreate,
    IncomingApplicationOut,
    MyApplicationOut,
    StatusUpdate,
)

router = APIRouter(prefix="/applications", tags=["Arizalar"])

STATUS_LABELS = {
    ApplicationStatus.new: "yangi",
    ApplicationStatus.in_review: "koʻrib chiqilmoqda",
    ApplicationStatus.accepted: "qabul qilindi",
    ApplicationStatus.rejected: "rad etildi",
}


def _my_app_query():
    return (
        select(Application)
        .options(joinedload(Application.vacancy).joinedload(Vacancy.company))
    )


@router.post("", response_model=MyApplicationOut, status_code=status.HTTP_201_CREATED)
def apply(
    data: ApplicationCreate,
    user: User = Depends(require_roles(UserRole.seeker)),
    db: Session = Depends(get_db),
):
    vacancy = db.get(Vacancy, data.vacancy_id)
    if vacancy is None or vacancy.status != VacancyStatus.active or vacancy.is_blocked:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vakansiya topilmadi yoki yopilgan")

    resume = db.scalar(select(Resume).where(Resume.user_id == user.id))
    if resume is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ariza yuborishdan oldin rezyume yarating (PUT /resumes/me)",
        )

    exists = db.scalar(
        select(Application.id).where(Application.vacancy_id == vacancy.id, Application.seeker_id == user.id)
    )
    if exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Siz bu vakansiyaga allaqachon ariza yuborgansiz")

    application = Application(vacancy_id=vacancy.id, seeker_id=user.id, message=data.message or None)
    db.add(application)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Siz bu vakansiyaga allaqachon ariza yuborgansiz")

    return db.scalar(_my_app_query().where(Application.id == application.id))


@router.get("/mine", response_model=list[MyApplicationOut])
def my_applications(
    user: User = Depends(require_roles(UserRole.seeker)),
    db: Session = Depends(get_db),
):
    return db.scalars(
        _my_app_query().where(Application.seeker_id == user.id).order_by(Application.created_at.desc(), Application.id.desc())
    ).unique().all()


@router.get("/vacancy/{vacancy_id}", response_model=list[IncomingApplicationOut])
def vacancy_applications(
    vacancy_id: int,
    user: User = Depends(require_roles(UserRole.employer)),
    db: Session = Depends(get_db),
):
    own = db.scalar(
        select(Vacancy.id).join(Company, Vacancy.company_id == Company.id).where(
            Vacancy.id == vacancy_id, Company.owner_id == user.id
        )
    )
    if own is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vakansiya topilmadi")

    return db.scalars(
        select(Application)
        .options(joinedload(Application.seeker).joinedload(User.resume))
        .where(Application.vacancy_id == vacancy_id)
        .order_by(Application.created_at.desc(), Application.id.desc())
    ).unique().all()


@router.patch("/{application_id}/status", response_model=IncomingApplicationOut)
def change_status(
    application_id: int,
    data: StatusUpdate,
    user: User = Depends(require_roles(UserRole.employer)),
    db: Session = Depends(get_db),
):
    application = db.scalar(
        select(Application)
        .join(Vacancy, Application.vacancy_id == Vacancy.id)
        .join(Company, Vacancy.company_id == Company.id)
        .options(joinedload(Application.vacancy), joinedload(Application.seeker).joinedload(User.resume))
        .where(Application.id == application_id, Company.owner_id == user.id)
    )
    if application is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ariza topilmadi")

    if application.status != data.status:
        application.status = data.status
        db.add(
            Notification(
                user_id=application.seeker_id,
                application_id=application.id,
                message=(
                    f"“{application.vacancy.title}” vakansiyasiga arizangiz holati "
                    f"oʻzgardi: {STATUS_LABELS[data.status]}"
                ),
            )
        )
        db.commit()
        db.refresh(application)
    return application