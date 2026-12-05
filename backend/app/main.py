from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.routers import admin, applications, auth, companies, notifications, resumes, vacancies

app = FastAPI(
    title=f"{settings.PROJECT_NAME} API",
    description="Online ish topish platformasi",
    version="0.5.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(resumes.router)
app.include_router(companies.router)
app.include_router(vacancies.router)
app.include_router(applications.router)
app.include_router(notifications.router)
app.include_router(admin.router)


@app.get("/")
def root() -> dict:
    return {"message": "IshTop API ishlayapti"}


@app.get("/health")
def health(db: Session = Depends(get_db)) -> dict:
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(status_code=503, detail="Maʼlumotlar bazasiga ulanib boʻlmadi")
    return {"status": "ok", "database": "connected"}