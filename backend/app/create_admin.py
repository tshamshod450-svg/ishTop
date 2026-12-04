"""Admin yaratish skripti. Ishga tushirish (backend papkasidan): python -m app.create_admin"""

import getpass

from sqlalchemy import select

from app.database import SessionLocal
from app.models import User, UserRole
from app.schemas import RegisterRequest
from app.security import hash_password


def main() -> None:
    email = input("Admin email: ").strip().lower()
    full_name = input("Toʻliq ism: ").strip() or "Administrator"
    password = getpass.getpass("Parol (kamida 8 belgi, harf va raqam; yozganingiz koʻrinmaydi): ")

    # Oddiy foydalanuvchi bilan bir xil qoidalarni tekshirish uchun RegisterRequest dan foydalanamiz
    try:
        data = RegisterRequest(email=email, password=password, full_name=full_name, role=UserRole.seeker)
    except Exception as exc:
        print(f"Maʼlumot yaroqsiz:\n{exc}")
        return

    with SessionLocal() as db:
        if db.scalar(select(User).where(User.email == data.email)):
            print("Bu email bilan foydalanuvchi allaqachon mavjud.")
            return
        admin = User(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
            role=UserRole.admin,
        )
        db.add(admin)
        db.commit()
        print(f"Admin yaratildi: {data.email}")


if __name__ == "__main__":
    main()