import pytest
from tests.conftest import auth_header


class TestOlympiadValidation:
    """Валидация полей олимпиады."""

    invalid_payloads = [
        # дата начала позже даты окончания
        {
            "title": "Плохая",
            "start_date": "2026-12-31",
            "end_date": "2026-01-01",
            "expected": 422,
        },
        # пустой title
        {
            "title": "",
            "start_date": "2026-01-01",
            "end_date": "2026-01-10",
            "expected": 422,
        },
        # неверный формат даты
        {
            "title": "Плохая дата",
            "start_date": "not-a-date",
            "end_date": "2026-01-10",
            "expected": 422,
        },
    ]

    @pytest.mark.parametrize("payload", invalid_payloads)
    def test_create_invalid(self, client, admin_token, payload):
        expected = payload.pop("expected")
        resp = client.post(
            "/api/v1/olympiads/",
            json=payload,
            headers=auth_header(admin_token),
        )
        assert resp.status_code == expected


class TestOlympiadCRUD:

    def test_create(self, client, admin_token):
        resp = client.post(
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

    def test_list_public(self, client, admin_token):
        client.post(
            "/api/v1/olympiads/",
            json={
                "title": "Публичная",
                "start_date": "2026-01-01",
                "end_date": "2026-01-10",
            },
            headers=auth_header(admin_token),
        )
        resp = client.get("/api/v1/olympiads/")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_filter_by_year(self, client, admin_token):
        for title, start in (("2026", "2026-05-01"), ("2025", "2025-05-01")):
            client.post(
                "/api/v1/olympiads/",
                json={
                    "title": title,
                    "start_date": start,
                    "end_date": start,
                },
                headers=auth_header(admin_token),
            )
        resp = client.get("/api/v1/olympiads/?year=2026")
        titles = [o["title"] for o in resp.json()]
        assert "2026" in titles
        assert "2025" not in titles

    def test_404(self, client):
        resp = client.get("/api/v1/olympiads/9999")
        assert resp.status_code == 404


class TestOlympiadUpdateDelete:

    def _create(self, client, admin_token):
        resp = client.post(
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

    def test_update_olympiad(self, client, admin_token):
        oid = self._create(client, admin_token)
        resp = client.patch(
            f"/api/v1/olympiads/{oid}",
            json={"title": "Обновлённая"},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 200
        assert resp.json()["title"] == "Обновлённая"

    def test_update_olympiad_not_found(self, client, admin_token):
        resp = client.patch(
            "/api/v1/olympiads/9999",
            json={"title": "X"},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 404

    def test_delete_olympiad(self, client, admin_token):
        oid = self._create(client, admin_token)
        resp = client.delete(
            f"/api/v1/olympiads/{oid}",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 204

    def test_delete_olympiad_not_found(self, client, admin_token):
        resp = client.delete(
            "/api/v1/olympiads/9999",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 404