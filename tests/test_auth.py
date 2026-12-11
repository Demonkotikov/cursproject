import pytest
from sqlalchemy import select

from app.models.role import Role
from tests.conftest import auth_header


class TestLogin:

    async def test_login_success(self, client, seed_roles, admin_token):
        assert isinstance(admin_token, str)
        assert len(admin_token) > 20

    invalid_credentials = [
        ("admin@test.com", "wrong", 401),
        ("nobody@test.com", "any", 401),
        ("", "", 422),
    ]

    @pytest.mark.parametrize("email, password, expected", invalid_credentials)
    async def test_login_invalid(self, client, seed_roles, admin_token,
                                 email, password, expected):
        resp = await client.post(
            "/api/v1/auth/login",
            data={"username": email, "password": password},
        )
        assert resp.status_code == expected

    async def test_login_blocked_user(self, client, db, seed_roles):
        from app.models.profile import Profile
        from app.core.security import get_password_hash

        result = await db.execute(select(Role).where(Role.name == "student"))
        student_role = result.scalar_one_or_none()

        db.add(Profile(
            email="blocked@test.com",
            hashed_password=get_password_hash("pass123"),
            last_name="Блоков",
            first_name="Блок",
            middle_name=None,
            role_id=student_role.id,
            is_active=False,
        ))
        await db.commit()

        resp = await client.post(
            "/api/v1/auth/login",
            data={"username": "blocked@test.com", "password": "pass123"},
        )
        assert resp.status_code == 403


class TestRegister:

    valid_payloads = [
        {
            "email": "new1@test.com",
            "password": "newpass123",
            "last_name": "Новиков",
            "first_name": "Новый",
            "middle_name": "Новичок",
        },
        {
            "email": "new2@test.com",
            "password": "longpass12345",
            "last_name": "Петров",
            "first_name": "Пётр",
            "middle_name": None,
        },
    ]

    @pytest.mark.parametrize("payload", valid_payloads)
    async def test_register_success(self, client, seed_roles, payload):
        resp = await client.post("/api/v1/auth/register", json=payload)
        assert resp.status_code == 201, resp.text
        data = resp.json()
        assert data["email"] == payload["email"]
        assert data["role"]["name"] == "student"
        assert "hashed_password" not in data

    invalid_payloads = [
        {
            "email": "short@test.com",
            "password": "123",
            "last_name": "Коротков",
            "first_name": "Короткий",
            "middle_name": None,
            "expected": 422,
        },
        {
            "email": "not-an-email",
            "password": "pass123",
            "last_name": "Плохин",
            "first_name": "Плохой",
            "middle_name": None,
            "expected": 422,
        },
        {
            "email": "ok@test.com",
            "password": "pass123",
            "last_name": "",
            "first_name": "Имя",
            "middle_name": None,
            "expected": 422,
        },
    ]

    @pytest.mark.parametrize("payload", invalid_payloads)
    async def test_register_invalid(self, client, seed_roles, payload):
        expected = payload.pop("expected")
        resp = await client.post("/api/v1/auth/register", json=payload)
        assert resp.status_code == expected

    async def test_register_duplicate_email(self, client, seed_roles, admin_token):
        resp = await client.post(
            "/api/v1/auth/register",
            json={
                "email": "admin@test.com",
                "password": "any123",
                "last_name": "Дубль",
                "first_name": "Дубль",
                "middle_name": None,
            },
        )
        assert resp.status_code == 400