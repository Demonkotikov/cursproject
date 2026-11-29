import pytest
from tests.conftest import auth_header


class TestUnauthenticated:
    """Без токена → 401/403."""

    protected_endpoints = [
        ("get", "/api/v1/profiles/me"),
        ("get", "/api/v1/profiles/"),
        ("post", "/api/v1/olympiads/"),
        ("post", "/api/v1/participations/"),
        ("post", "/api/v1/roles/"),
    ]

    @pytest.mark.parametrize("method, url", protected_endpoints)
    def test_no_token(self, client, method, url):
        resp = getattr(client, method)(url)
        assert resp.status_code in (401, 403, 422), f"{method.upper()} {url}"


class TestStudentForbidden:
    """Студенту запрещены админские действия → 403."""

    forbidden = [
        ("post", "/api/v1/olympiads/",
         {"title": "X", "start_date": "2026-01-01", "end_date": "2026-01-10"}),
        ("post", "/api/v1/roles/", {"name": "new_role"}),
        ("get", "/api/v1/profiles/", None),
        ("delete", "/api/v1/olympiads/1", None),
    ]

    @pytest.mark.parametrize("method, url, payload", forbidden)
    def test_student_forbidden(self, client, student_token, method, url, payload):
        kwargs = {"json": payload} if payload else {}
        resp = getattr(client, method)(
            url, headers=auth_header(student_token), **kwargs
        )
        assert resp.status_code == 403


class TestAdminAllowed:
    """Админу разрешено всё."""

    def test_admin_can_create_olympiad(self, client, admin_token):
        resp = client.post(
            "/api/v1/olympiads/",
            json={
                "title": "Админская",
                "start_date": "2026-01-01",
                "end_date": "2026-01-10",
            },
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 201, resp.text

    def test_admin_can_create_role(self, client, admin_token):
        resp = client.post(
            "/api/v1/roles/",
            json={"name": "methodist"},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 201, resp.text

    def test_admin_can_list_profiles(self, client, admin_token):
        resp = client.get(
            "/api/v1/profiles/", headers=auth_header(admin_token)
        )
        assert resp.status_code == 200


class TestTeacherAllowed:
    """Преподавателю разрешён просмотр."""

    def test_teacher_can_list_profiles(self, client, teacher_token):
        resp = client.get(
            "/api/v1/profiles/", headers=auth_header(teacher_token)
        )
        assert resp.status_code == 200

    def test_teacher_cannot_create_olympiad(self, client, teacher_token):
        resp = client.post(
            "/api/v1/olympiads/",
            json={"title": "X", "start_date": "2026-01-01", "end_date": "2026-01-10"},
            headers=auth_header(teacher_token),
        )
        assert resp.status_code == 403