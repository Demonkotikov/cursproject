import pytest
from tests.conftest import auth_header


class TestUnauthenticated:

    protected_endpoints = [
        ("get", "/api/v1/profiles/me", None),
        ("get", "/api/v1/profiles/", None),
        ("post", "/api/v1/olympiads/", {"title": "X", "start_date": "2026-01-01", "end_date": "2026-01-10"}),
        ("post", "/api/v1/participations/", {"olympiad_id": 1}),
        ("post", "/api/v1/roles/", {"name": "x"}),
    ]

    @pytest.mark.parametrize("method, url, payload", protected_endpoints)
    async def test_no_token(self, client, method, url, payload):
        kwargs = {"json": payload} if payload else {}
        resp = await getattr(client, method)(url, **kwargs)
        assert resp.status_code in (401, 403, 422), f"{method.upper()} {url}"


class TestStudentForbidden:

    forbidden = [
        ("post", "/api/v1/olympiads/",
         {"title": "X", "start_date": "2026-01-01", "end_date": "2026-01-10"}),
        ("post", "/api/v1/roles/", {"name": "new_role"}),
        ("get", "/api/v1/profiles/", None),
        ("delete", "/api/v1/olympiads/1", None),
    ]

    @pytest.mark.parametrize("method, url, payload", forbidden)
    async def test_student_forbidden(self, client, student_token, method, url, payload):
        kwargs = {"json": payload} if payload else {}
        resp = await getattr(client, method)(
            url, headers=auth_header(student_token), **kwargs
        )
        assert resp.status_code == 403


class TestAdminAllowed:

    async def test_admin_can_create_olympiad(self, client, admin_token):
        resp = await client.post(
            "/api/v1/olympiads/",
            json={
                "title": "Админская",
                "start_date": "2026-01-01",
                "end_date": "2026-01-10",
            },
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 201, resp.text

    async def test_admin_can_create_role(self, client, admin_token):
        resp = await client.post(
            "/api/v1/roles/",
            json={"name": "methodist"},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 201, resp.text

    async def test_admin_can_list_profiles(self, client, admin_token):
        resp = await client.get(
            "/api/v1/profiles/", headers=auth_header(admin_token)
        )
        assert resp.status_code == 200


class TestTeacherAllowed:

    async def test_teacher_can_list_profiles(self, client, teacher_token):
        resp = await client.get(
            "/api/v1/profiles/", headers=auth_header(teacher_token)
        )
        assert resp.status_code == 200

    async def test_teacher_cannot_create_olympiad(self, client, teacher_token):
        resp = await client.post(
            "/api/v1/olympiads/",
            json={"title": "X", "start_date": "2026-01-01", "end_date": "2026-01-10"},
            headers=auth_header(teacher_token),
        )
        assert resp.status_code == 403