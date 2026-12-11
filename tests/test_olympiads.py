import pytest
from datetime import date
from sqlalchemy import select

from app.models.olympiad import Olympiad
from tests.conftest import auth_header


async def _make_olympiad(db, title="Тестовая", start=None, end=None):
    o = Olympiad(
        title=title,
        description=None,
        start_date=start or date(2026, 1, 1),
        end_date=end or date(2026, 1, 10),
    )
    db.add(o)
    await db.commit()
    await db.refresh(o)
    return o


class TestOlympiadValidation:

    invalid_payloads = [
        {"title": "Плохая", "start_date": "2026-12-31", "end_date": "2026-01-01", "expected": 422},
        {"title": "", "start_date": "2026-01-01", "end_date": "2026-01-10", "expected": 422},
        {"title": "Плохая дата", "start_date": "not-a-date", "end_date": "2026-01-10", "expected": 422},
    ]

    @pytest.mark.parametrize("payload", invalid_payloads)
    async def test_create_invalid(self, client, admin_token, payload):
        expected = payload.pop("expected")
        resp = await client.post(
            "/api/v1/olympiads/",
            json=payload,
            headers=auth_header(admin_token),
        )
        assert resp.status_code == expected


class TestOlympiadCRUD:

    async def test_create(self, client, admin_token):
        resp = await client.post(
            "/api/v1/olympiads/",
            json={
                "title": "Олимпиада по Python",
                "description": "Тест",
                "start_date": "2026-01-01",
                "end_date": "2026-01-10",
            },
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 201, resp.text
        assert resp.json()["title"] == "Олимпиада по Python"

    async def test_list_public(self, client, db, admin_token):
        await _make_olympiad(db, "Публичная")
        resp = await client.get("/api/v1/olympiads/")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    async def test_filter_by_year(self, client, db, admin_token):
        await _make_olympiad(db, "2026", date(2026, 5, 1), date(2026, 5, 10))
        await _make_olympiad(db, "2025", date(2025, 5, 1), date(2025, 5, 10))
        resp = await client.get("/api/v1/olympiads/?year=2026")
        titles = [o["title"] for o in resp.json()]
        assert "2026" in titles
        assert "2025" not in titles

    async def test_404(self, client, db):        # ← добавили db
        resp = await client.get("/api/v1/olympiads/9999")
        assert resp.status_code == 404


class TestOlympiadUpdateDelete:

    async def _create(self, client, admin_token):
        resp = await client.post(
            "/api/v1/olympiads/",
            json={
                "title": "Оригинал",
                "start_date": "2026-01-01",
                "end_date": "2026-01-10",
            },
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 201
        return resp.json()["id"]

    async def test_update_olympiad(self, client, admin_token):
        oid = await self._create(client, admin_token)
        resp = await client.patch(
            f"/api/v1/olympiads/{oid}",
            json={"title": "Обновлённая"},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 200
        assert resp.json()["title"] == "Обновлённая"

    async def test_update_olympiad_not_found(self, client, admin_token):
        resp = await client.patch(
            "/api/v1/olympiads/9999",
            json={"title": "X"},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 404

    async def test_delete_olympiad(self, client, admin_token):
        oid = await self._create(client, admin_token)
        resp = await client.delete(
            f"/api/v1/olympiads/{oid}",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 204

    async def test_delete_olympiad_not_found(self, client, admin_token):
        resp = await client.delete(
            "/api/v1/olympiads/9999",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 404