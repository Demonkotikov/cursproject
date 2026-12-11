import pytest
from datetime import date
from sqlalchemy import select

from app.models.olympiad import Olympiad
from app.models.profile import Profile
from tests.conftest import auth_header


async def _make_olympiad(db):
    o = Olympiad(
        title="Тестовая",
        description=None,
        start_date=date(2026, 1, 1),
        end_date=date(2026, 1, 10),
    )
    db.add(o)
    await db.commit()
    await db.refresh(o)
    return o


class TestParticipation:

    async def test_student_self_register(self, client, db, student_token, seed_roles):
        o = await _make_olympiad(db)
        resp = await client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id},
            headers=auth_header(student_token),
        )
        assert resp.status_code == 201, resp.text
        result = await db.execute(select(Profile).where(Profile.email == "student@test.com"))
        student = result.scalar_one_or_none()
        assert resp.json()["student_id"] == student.id

    async def test_student_cannot_set_other_id(self, client, db, student_token, seed_roles):
        o = await _make_olympiad(db)
        resp = await client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id, "student_id": 999},
            headers=auth_header(student_token),
        )
        assert resp.status_code in (201, 422)
        if resp.status_code == 201:
            result = await db.execute(select(Profile).where(Profile.email == "student@test.com"))
            student = result.scalar_one_or_none()
            assert resp.json()["student_id"] == student.id
            assert resp.json()["student_id"] != 999

    async def test_admin_cannot_register(self, client, db, admin_token, seed_roles):
        o = await _make_olympiad(db)
        resp = await client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 403

    async def test_duplicate(self, client, db, student_token, seed_roles):
        o = await _make_olympiad(db)
        await client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id},
            headers=auth_header(student_token),
        )
        resp = await client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id},
            headers=auth_header(student_token),
        )
        assert resp.status_code == 400

    async def test_my_participations(self, client, db, student_token, seed_roles):
        o = await _make_olympiad(db)
        await client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id},
            headers=auth_header(student_token),
        )
        resp = await client.get(
            "/api/v1/participations/me",
            headers=auth_header(student_token),
        )
        assert resp.status_code == 200
        assert len(resp.json()) == 1


class TestParticipationDelete:

    async def test_delete_participation_admin(self, client, db, admin_token, student_token, seed_roles):
        o = await _make_olympiad(db)
        await client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id},
            headers=auth_header(student_token),
        )
        resp = await client.get(
            "/api/v1/participations/me",
            headers=auth_header(student_token),
        )
        pid = resp.json()[0]["id"]

        resp = await client.delete(
            f"/api/v1/participations/{pid}",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 204

    async def test_delete_participation_not_found(self, client, admin_token):
        resp = await client.delete(
            "/api/v1/participations/9999",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 404