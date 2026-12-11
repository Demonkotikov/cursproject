import os
os.environ["TESTING"] = "true"

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
)
from sqlalchemy.pool import StaticPool

from app.db.database import Base
from app.db.session import get_db
from app.main import app
from app.models.role import Role
from app.models.profile import Profile
from app.core.security import get_password_hash


TEST_DATABASE_URL = "sqlite+aiosqlite://"

engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture
async def db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with TestingSessionLocal() as session:
        yield session
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest_asyncio.fixture
async def seed_roles(db):
    for name in ("admin", "teacher", "student"):
        db.add(Role(name=name))
    await db.commit()


async def _make_user_and_token(client, db, email, password, role_name, is_active=True):
    result = await db.execute(select(Role).where(Role.name == role_name))
    role = result.scalar_one_or_none()

    db.add(Profile(
        email=email,
        hashed_password=get_password_hash(password),
        last_name="Тестов",
        first_name="Тест",
        middle_name=None,
        role_id=role.id,
        is_active=is_active,
    ))
    await db.commit()

    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest_asyncio.fixture
async def admin_token(client, db, seed_roles):
    return await _make_user_and_token(client, db, "admin@test.com", "admin123", "admin")


@pytest_asyncio.fixture
async def student_token(client, db, seed_roles):
    return await _make_user_and_token(client, db, "student@test.com", "student123", "student")


@pytest_asyncio.fixture
async def teacher_token(client, db, seed_roles):
    return await _make_user_and_token(client, db, "teacher@test.com", "teacher123", "teacher")


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}