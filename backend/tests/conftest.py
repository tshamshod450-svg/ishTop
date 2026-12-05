import os

# Muhim: bu qatorlar app modullari import qilinishidan OLDIN turishi kerak.
# Testlar haqiqiy .env va PostgreSQL ga umuman tegmaydi.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-secret-key-only-for-tests-0123456789"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import User, UserRole
from app.security import hash_password

PASSWORD = "Parol1234"


@pytest.fixture()
def db_session():
    """Har test uchun xotiradagi toza SQLite baza."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def register(client, email, role="seeker", full_name="Test Foydalanuvchi", password=PASSWORD):
    return client.post(
        "/auth/register",
        json={"email": email, "password": password, "full_name": full_name, "role": role},
    )


def login(client, email, password=PASSWORD):
    return client.post("/auth/login", data={"username": email, "password": password})


def auth_headers(client, email, role="seeker"):
    """Ro'yxatdan o'tadi (bo'lmasa), kiradi va Authorization sarlavhasini qaytaradi."""
    register(client, email, role=role)
    token = login(client, email).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def seeker_headers(client):
    return auth_headers(client, "seeker@example.com", "seeker")


@pytest.fixture()
def employer_headers(client):
    return auth_headers(client, "employer@example.com", "employer")


@pytest.fixture()
def admin_headers(client, db_session):
    admin = User(
        email="admin@example.com",
        hashed_password=hash_password("Admin12345"),
        full_name="Administrator",
        role=UserRole.admin,
    )
    db_session.add(admin)
    db_session.commit()
    token = login(client, "admin@example.com", "Admin12345").json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


COMPANY = {"name": "TechUz", "city": "Toshkent", "industry": "IT"}

VACANCY = {
    "title": "Python dasturchi",
    "city": "Toshkent",
    "industry": "IT",
    "salary_min": 8000000,
    "salary_max": 15000000,
    "employment_type": "full_time",
    "description": "FastAPI va PostgreSQL bilan ishlash tajribasi kerak.",
}

RESUME = {
    "full_name": "Ali Valiyev",
    "city": "Toshkent",
    "industry": "IT",
    "experience_years": 2,
    "skills": ["Python", "FastAPI", "python"],
}


@pytest.fixture()
def vacancy(client, employer_headers):
    """Kompaniyali ish beruvchi va bitta faol vakansiya. Vakansiya JSON ini qaytaradi."""
    client.put("/companies/me", json=COMPANY, headers=employer_headers)
    response = client.post("/vacancies", json=VACANCY, headers=employer_headers)
    assert response.status_code == 201
    return response.json()