from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_roles
from app.models import Resume, User, UserRole
from app.schemas_jobs import ResumeIn, ResumeOut

router = APIRouter(prefix="/resumes", tags=["Rezyume"])


@router.get("/me", response_model=ResumeOut)
def get_my_resume(
    user: User = Depends(require_roles(UserRole.seeker)),
    db: Session = Depends(get_db),
):
    resume = db.scalar(select(Resume).where(Resume.user_id == user.id))
    if resume is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rezyume hali yaratilmagan")
    return resume


@router.put("/me", response_model=ResumeOut)
def save_my_resume(
    data: ResumeIn,
    user: User = Depends(require_roles(UserRole.seeker)),
    db: Session = Depends(get_db),
):
    """Rezyume boʻlmasa yaratadi, boʻlsa yangilaydi."""
    values = data.model_dump()
    values["skills"] = ",".join(data.skills) if data.skills else None

    resume = db.scalar(select(Resume).where(Resume.user_id == user.id))
    if resume is None:
        resume = Resume(user_id=user.id, **values)
        db.add(resume)
    else:
        for key, value in values.items():
            setattr(resume, key, value)

    db.commit()
    db.refresh(resume)
    return resume