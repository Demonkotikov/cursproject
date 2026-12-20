from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import select

from app.core.config import settings
from app.db.database import Base, engine
from app.db.session import AsyncSessionLocal
from app.models.role import Role
from app.models.profile import Profile
from app.core.security import get_password_hash

from app.api.v1 import (
    auth_api_router, role_api_router, profile_api_router,
    olympiad_api_router, participation_api_router, report_api_router,
)


async def seed_db():
    async with AsyncSessionLocal() as db:
        for role_name in ("admin", "teacher", "student"):
            result = await db.execute(select(Role).where(Role.name == role_name))
            if not result.scalar_one_or_none():
                db.add(Role(name=role_name))
        await db.commit()

        result = await db.execute(select(Role).where(Role.name == "admin"))
        admin_role = result.scalar_one_or_none()
        result = await db.execute(select(Profile).where(Profile.email == "admin@example.com"))
        if admin_role and not result.scalar_one_or_none():
            db.add(Profile(
                email="admin@example.com",
                hashed_password=get_password_hash("admin123"),
                last_name="Админов",
                first_name="Админ",
                middle_name="Админович",
                role_id=admin_role.id,
                is_active=True,
            ))
            await db.commit()
            print("✅ Админ создан: admin@example.com / admin123")


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not settings.TESTING:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        await seed_db()
        print("✅ Приложение готово к работе.")
    yield
    await engine.dispose()


app = FastAPI(
    title="АРМ для олимпиад",
    description="Автоматизированное рабочее место для учёта участия студентов в олимпиадах",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth_api_router.router, prefix="/api/v1")
app.include_router(role_api_router.router, prefix="/api/v1")
app.include_router(profile_api_router.router, prefix="/api/v1")
app.include_router(olympiad_api_router.router, prefix="/api/v1")
app.include_router(participation_api_router.router, prefix="/api/v1")
app.include_router(report_api_router.router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"message": "АРМ для олимпиад — API работает", "docs": "/docs"}