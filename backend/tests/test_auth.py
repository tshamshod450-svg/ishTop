from sqlalchemy import select

from app.models import User
from tests.conftest import PASSWORD, login, register


def test_register_success_hides_password(client):
    response = register(client, "ali@example.com")
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "ali@example.com"
    assert body["role"] == "seeker"
    assert "password" not in body
    assert "hashed_password" not in body


def test_password_is_stored_hashed(client, db_session):
    register(client, "ali@example.com")
    user = db_session.scalar(select(User).where(User.email == "ali@example.com"))
    assert user.hashed_password != PASSWORD
    assert user.hashed_password.startswith("$2b$")


def test_register_duplicate_email_conflict(client):
    register(client, "ali@example.com")
    assert register(client, "ali@example.com").status_code == 409


def test_register_admin_role_rejected(client):
    assert register(client, "x@example.com", role="admin").status_code == 422


def test_register_weak_password_rejected(client):
    assert register(client, "x@example.com", password="abcdefgh").status_code == 422
    assert register(client, "y@example.com", password="short1").status_code == 422


def test_login_success_and_me(client):
    register(client, "ali@example.com")
    response = login(client, "ali@example.com")
    assert response.status_code == 200
    token = response.json()["access_token"]
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "ali@example.com"


def test_login_wrong_password(client):
    register(client, "ali@example.com")
    assert login(client, "ali@example.com", "Notogri999").status_code == 401


def test_login_unknown_email(client):
    assert login(client, "yoq@example.com").status_code == 401


def test_me_requires_token(client):
    assert client.get("/auth/me").status_code == 401
    assert client.get("/auth/me", headers={"Authorization": "Bearer yaroqsiz"}).status_code == 401