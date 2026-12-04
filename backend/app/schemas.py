from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models import UserRole


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    full_name: str = Field(min_length=2, max_length=150)
    role: UserRole

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()

    @field_validator("full_name")
    @classmethod
    def clean_full_name(cls, v: str) -> str:
        v = " ".join(v.split())
        if len(v) < 2:
            raise ValueError("Ism kamida 2 ta belgidan iborat boʻlishi kerak")
        return v

    @field_validator("password")
    @classmethod
    def check_password(cls, v: str) -> str:
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Parol juda uzun (bcrypt chegarasi: 72 bayt)")
        if not any(c.isalpha() for c in v) or not any(c.isdigit() for c in v):
            raise ValueError("Parolda kamida bitta harf va bitta raqam boʻlishi kerak")
        return v

    @field_validator("role")
    @classmethod
    def check_role(cls, v: UserRole) -> UserRole:
        if v not in (UserRole.seeker, UserRole.employer):
            raise ValueError("Rol faqat 'seeker' yoki 'employer' boʻlishi mumkin")
        return v


class UserOut(BaseModel):
    """Foydalanuvchi haqida javob. hashed_password bu yerda YOʻQ, shuning uchun hech qachon chiqmaydi."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"