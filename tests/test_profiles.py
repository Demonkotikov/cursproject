import pytest
from sqlalchemy import select

from app.models.profile import Profile
from app.models.role import Role
from app.core.security import get_password_hash
from tests.conftest import auth_header


class TestProfileMe:

    async def test_read_me(self, client, admin_token):
        resp = await client.get(
            "/api/v1/profiles/me", headers=auth_header(admin_token)
        )
        assert resp.status_code == 200
        assert resp.json()["email"] == "admin@test.com"

    async def test_update_me(self, client, student_token):
        resp = await client.patch(
            "/api/v1/profiles/me",
            json={"last_name": "Новофамилиев"},
            headers=auth_header(student_token),
        )
        assert resp.status_code == 200
        assert resp.json()["last_name"] == "Новофамилиев"


class TestProfileAdmin:

    async def test_get_profile_by_id(self, client, db, admin_token, seed_roles):
        result = await db.execute(select(Profile).where(Profile.email == "admin@test.com"))
        me = result.scalar_one_or_none()
        resp = await client.get(
            f"/api/v1/profiles/{me.id}",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 200
        assert resp.json()["email"] == "admin@test.com"

    async def test_get_profile_not_found(self, client, admin_token):
        resp = await client.get(
            "/api/v1/profiles/9999",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 404

    async def test_admin_create_teacher(self, client, db, admin_token, seed_roles):
        result = await db.execute(select(Role).where(Role.name == "teacher"))
        teacher_role = result.scalar_one_or_none()
        resp = await client.post(
            "/api/v1/profiles/",
            json={
                "email": "new_teacher@test.com",
                "password": "pass123",
                "last_name": "Новый",
                "first_name": "Преподаватель",
                "middle_name": None,
                "role_id": teacher_role.id,
            },
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 201, resp.text
        assert resp.json()["role"]["name"] == "teacher"

    async def test_update_profile_admin(self, client, db, admin_token, seed_roles):
        result = await db.execute(select(Profile).where(Profile.email == "student@test.com"))
        student = result.scalar_one_or_none()
        if not student:
            result = await db.execute(select(Role).where(Role.name == "student"))
            student_role = result.scalar_one_or_none()
            student = Profile(
                email="student@test.com",
                hashed_password=get_password_hash("student123"),
                last_name="Студентов",
                first_name="Студент",
                middle_name=None,
                role_id=student_role.id,
                is_active=True,
            )
            db.add(student)
            await db.commit()
            await db.refresh(student)

        resp = await client.patch(
            f"/api/v1/profiles/{student.id}",
            json={"last_name": "Новофамилиев"},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 200
        assert resp.json()["last_name"] == "Новофамилиев"

    async def test_delete_profile_admin(self, client, db, admin_token, seed_roles):
        result = await db.execute(select(Role).where(Role.name == "student"))
        student_role = result.scalar_one_or_none()
        victim = Profile(
            email="victim@test.com",
            hashed_password=get_password_hash("pass123"),
            last_name="Жертва",
            first_name="Жертва",
            middle_name=None,
            role_id=student_role.id,
            is_active=True,
        )
        db.add(victim)
        await db.commit()
        await db.refresh(victim)

        resp = await client.delete(
            f"/api/v1/profiles/{victim.id}",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 204

    async def test_admin_cannot_delete_self(self, client, admin_token):
        me = await client.get(
            "/api/v1/profiles/me", headers=auth_header(admin_token)
        )
        me_data = me.json()
        resp = await client.delete(
            f"/api/v1/profiles/{me_data['id']}",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 400

    async def test_delete_profile_not_found(self, client, admin_token):
        resp = await client.delete(
            "/api/v1/profiles/9999",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 404