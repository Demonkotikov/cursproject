import os
os.environ["TESTING"] = "true"   # ← до импорта app.main

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import Base
from app.db.session import get_db
from app.main import app
from app.models.role import Role
from app.models.profile import Profile
from app.core.security import get_password_hash


TEST_DATABASE_URL = "sqlite://"
engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function")
def db():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="function")
def seed_roles(db):
    for name in ("admin", "teacher", "student"):
        db.add(Role(name=name))
    db.commit()


def _make_user_and_token(client, db, email, password, role_name, is_active=True):
    role = db.query(Role).filter(Role.name == role_name).first()
    db.add(Profile(
        email=email,
        hashed_password=get_password_hash(password),
        last_name="Тестов",
        first_name="Тест",
        middle_name=None,
        role_id=role.id,
        is_active=is_active,
    ))
    db.commit()
    # ВАЖНО: подставьте свой формат логина — json= или data=
    resp = client.post(
    "/api/v1/auth/login",
    data={"username": email, "password": password},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest.fixture(scope="function")
def admin_token(client, db, seed_roles):
    return _make_user_and_token(client, db, "admin@test.com", "admin123", "admin")


@pytest.fixture(scope="function")
def student_token(client, db, seed_roles):
    return _make_user_and_token(client, db, "student@test.com", "student123", "student")


@pytest.fixture(scope="function")
def teacher_token(client, db, seed_roles):
    return _make_user_and_token(client, db, "teacher@test.com", "teacher123", "teacher")


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}