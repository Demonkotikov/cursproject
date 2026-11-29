from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.db.database import Base, engine
from app.db.session import SessionLocal
from app.models.role import Role
from app.models.profile import Profile
from app.core.security import get_password_hash

from app.api.v1 import (
    auth_api_router,
    role_api_router,
    profile_api_router,
    olympiad_api_router,
    participation_api_router,
)


def seed_db() -> None:
    """Создаёт базовые роли и админа, если их ещё нет. Не удаляет данные."""
    db = SessionLocal()
    try:
        # 1. Роли
        for role_name in ("admin", "teacher", "student"):
            if not db.query(Role).filter(Role.name == role_name).first():
                db.add(Role(name=role_name))
        db.commit()

        # 2. Админ
        admin_role = db.query(Role).filter(Role.name == "admin").first()
        if admin_role and not db.query(Profile).filter(
            Profile.email == "admin@example.com"
        ).first():
            db.add(Profile(
                email="admin@example.com",
                hashed_password=get_password_hash("admin123"),
                last_name="Админов",
                first_name="Админ",
                middle_name="Админович",
                role_id=admin_role.id,
                is_active=True,
            ))
            db.commit()
            print("✅ Админ создан: admin@example.com / admin123")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- startup ---
    if not settings.TESTING:
        # Создаём таблицы, если их нет. НЕ удаляем существующие данные.
        Base.metadata.create_all(bind=engine)
        seed_db()
        print("✅ Приложение готово к работе.")
    yield
    # --- shutdown ---
    print("👋 Остановка приложения.")


app = FastAPI(
    title="АРМ для олимпиад",
    description="Автоматизированное рабочее место для учёта участия студентов в олимпиадах",
    version="1.0.0",
    lifespan=lifespan,
)

# ---------- Роутеры ----------
app.include_router(auth_api_router.router, prefix="/api/v1")
app.include_router(role_api_router.router, prefix="/api/v1")
app.include_router(profile_api_router.router, prefix="/api/v1")
app.include_router(olympiad_api_router.router, prefix="/api/v1")
app.include_router(participation_api_router.router, prefix="/api/v1")


@app.get("/", tags=["Корень"])
def root():
    return {"message": "АРМ для олимпиад — API работает", "docs": "/docs"}