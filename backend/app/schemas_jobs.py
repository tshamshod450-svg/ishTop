import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models import EmploymentType, VacancyStatus

TAG_RE = re.compile(r"<[^>]*>")
CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def clean_text(value: str) -> str:
    """HTML teglarni va boshqaruv belgilarini olib tashlaydi (XSS ga qarshi)."""
    value = TAG_RE.sub("", value)
    value = CTRL_RE.sub("", value)
    return value.strip()


def blank_to_none(value):
    return value or None


class CleanModel(BaseModel):
    """Kiruvchi maʼlumotlar uchun asos: barcha matn maydonlari avtomatik tozalanadi."""

    @field_validator("*", mode="before")
    @classmethod
    def _clean_strings(cls, v):
        if type(v) is str:  # enum lar tegilmaydi
            return clean_text(v)
        return v


# ---------- Rezyume ----------
class ResumeIn(CleanModel):
    full_name: str = Field(min_length=2, max_length=150)
    city: str = Field(min_length=2, max_length=100)
    industry: str = Field(min_length=2, max_length=100)
    experience_years: int = Field(default=0, ge=0, le=60)
    experience: str | None = Field(default=None, max_length=5000)
    skills: list[str] = Field(default_factory=list)
    about: str | None = Field(default=None, max_length=3000)

    @field_validator("skills", mode="before")
    @classmethod
    def _clean_skills(cls, v):
        if v is None:
            return []
        if not isinstance(v, list):
            raise ValueError("Koʻnikmalar roʻyxat boʻlishi kerak")
        if len(v) > 30:
            raise ValueError("Koʻnikmalar soni 30 tadan oshmasligi kerak")
        result: list[str] = []
        seen: set[str] = set()
        for item in v:
            if not isinstance(item, str):
                raise ValueError("Har bir koʻnikma matn boʻlishi kerak")
            skill = " ".join(clean_text(item).replace(",", " ").split())
            if len(skill) > 50:
                raise ValueError("Bitta koʻnikma 50 belgidan oshmasligi kerak")
            if skill and skill.lower() not in seen:
                seen.add(skill.lower())
                result.append(skill)
        return result

    @field_validator("experience", "about", mode="after")
    @classmethod
    def _blank(cls, v):
        return blank_to_none(v)


class ResumeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    city: str
    industry: str
    experience_years: int
    experience: str | None
    skills: list[str]
    about: str | None
    created_at: datetime
    updated_at: datetime

    @field_validator("skills", mode="before")
    @classmethod
    def _skills_to_list(cls, v):
        if v is None:
            return []
        if isinstance(v, str):
            return [s.strip() for s in v.split(",") if s.strip()]
        return v


# ---------- Kompaniya ----------
class CompanyIn(CleanModel):
    name: str = Field(min_length=2, max_length=200)
    city: str | None = Field(default=None, max_length=100)
    industry: str | None = Field(default=None, max_length=100)
    website: str | None = Field(default=None, max_length=255)
    description: str | None = Field(default=None, max_length=5000)

    @field_validator("city", "industry", "website", "description", mode="after")
    @classmethod
    def _blank(cls, v):
        return blank_to_none(v)

    @field_validator("website", mode="after")
    @classmethod
    def _check_website(cls, v):
        if v is not None and not re.match(r"^https?://[^\s]+$", v, re.IGNORECASE):
            raise ValueError("Veb-sayt manzili http:// yoki https:// bilan boshlanishi kerak")
        return v


class CompanyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    city: str | None
    industry: str | None
    website: str | None
    description: str | None
    created_at: datetime


class CompanyShort(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    city: str | None


# ---------- Vakansiya ----------
def validate_vacancy_rules(city, is_remote, salary_min, salary_max) -> None:
    if not is_remote and not city:
        raise ValueError("Shahar koʻrsatilishi kerak (masofaviy ish boʻlsa, 'masofaviy' ni belgilang)")
    if salary_min is not None and salary_max is not None and salary_min > salary_max:
        raise ValueError("Minimal maosh maksimal maoshdan katta boʻlishi mumkin emas")


class VacancyCreate(CleanModel):
    title: str = Field(min_length=3, max_length=200)
    city: str | None = Field(default=None, max_length=100)
    is_remote: bool = False
    industry: str = Field(min_length=2, max_length=100)
    salary_min: int | None = Field(default=None, ge=0, le=1_000_000_000)
    salary_max: int | None = Field(default=None, ge=0, le=1_000_000_000)
    employment_type: EmploymentType = EmploymentType.full_time
    description: str = Field(min_length=10, max_length=10000)

    @field_validator("city", mode="after")
    @classmethod
    def _blank(cls, v):
        return blank_to_none(v)

    @model_validator(mode="after")
    def _rules(self):
        validate_vacancy_rules(self.city, self.is_remote, self.salary_min, self.salary_max)
        return self


class VacancyUpdate(CleanModel):
    """Qisman tahrirlash: faqat yuborilgan maydonlar oʻzgaradi."""

    title: str | None = Field(default=None, min_length=3, max_length=200)
    city: str | None = Field(default=None, max_length=100)
    is_remote: bool | None = None
    industry: str | None = Field(default=None, min_length=2, max_length=100)
    salary_min: int | None = Field(default=None, ge=0, le=1_000_000_000)
    salary_max: int | None = Field(default=None, ge=0, le=1_000_000_000)
    employment_type: EmploymentType | None = None
    description: str | None = Field(default=None, min_length=10, max_length=10000)

    @field_validator("title", "industry", "description", "employment_type", "is_remote", mode="after")
    @classmethod
    def _not_null(cls, v):
        if v is None:
            raise ValueError("Bu maydon boʻsh boʻlishi mumkin emas")
        return v

    @field_validator("city", mode="after")
    @classmethod
    def _blank(cls, v):
        return blank_to_none(v)


class VacancyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    city: str | None
    is_remote: bool
    industry: str
    salary_min: int | None
    salary_max: int | None
    employment_type: EmploymentType
    description: str
    status: VacancyStatus
    is_blocked: bool
    created_at: datetime
    updated_at: datetime
    company: CompanyShort


class VacancyPage(BaseModel):
    items: list[VacancyOut]
    total: int
    page: int
    page_size: int
    pages: int


class VacancyFilters(BaseModel):
    cities: list[str]
    industries: list[str]