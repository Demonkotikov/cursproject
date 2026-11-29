import pytest
from datetime import date
from tests.conftest import auth_header
from app.models.olympiad import Olympiad
from app.models.profile import Profile


def _make_olympiad(db):
    o = Olympiad(
        title="Тестовая",
        description=None,
        start_date=date(2026, 1, 1),
        end_date=date(2026, 1, 10),
    )
    db.add(o)
    db.commit()
    db.refresh(o)
    return o


class TestParticipation:
    """Запись на олимпиаду — student_id берётся из токена."""

    def test_student_self_register(self, client, db, student_token, seed_roles):
        o = _make_olympiad(db)
        resp = client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id},
            headers=auth_header(student_token),
        )
        assert resp.status_code == 201, resp.text
        student = db.query(Profile).filter(Profile.email == "student@test.com").first()
        assert resp.json()["student_id"] == student.id

    def test_student_cannot_set_other_id(
        self, client, db, student_token, seed_roles
    ):
        """Если в теле чужой student_id — он не применяется."""
        o = _make_olympiad(db)
        resp = client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id, "student_id": 999},
            headers=auth_header(student_token),
        )
        # 201 (поле проигнорировано) или 422 (поле запрещено) — оба безопасны
        assert resp.status_code in (201, 422)
        if resp.status_code == 201:
            student = db.query(Profile).filter(
                Profile.email == "student@test.com"
            ).first()
            assert resp.json()["student_id"] == student.id
            assert resp.json()["student_id"] != 999

    def test_admin_cannot_register(self, client, db, admin_token, seed_roles):
        o = _make_olympiad(db)
        resp = client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 403

    def test_duplicate(self, client, db, student_token, seed_roles):
        o = _make_olympiad(db)
        client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id},
            headers=auth_header(student_token),
        )
        resp = client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id},
            headers=auth_header(student_token),
        )
        assert resp.status_code == 400

    def test_my_participations(self, client, db, student_token, seed_roles):
        o = _make_olympiad(db)
        client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id},
            headers=auth_header(student_token),
        )
        resp = client.get(
            "/api/v1/participations/me",
            headers=auth_header(student_token),
        )
        assert resp.status_code == 200
        assert len(resp.json()) == 1



class TestParticipationDelete:

    def test_delete_participation_admin(self, client, db, admin_token, student_token, seed_roles):
        o = _make_olympiad(db)
        client.post(
            "/api/v1/participations/",
            json={"olympiad_id": o.id},
            headers=auth_header(student_token),
        )
        # достанем id записи
        resp = client.get(
            "/api/v1/participations/me",
            headers=auth_header(student_token),
        )
        pid = resp.json()[0]["id"]

        resp = client.delete(
            f"/api/v1/participations/{pid}",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 204

    def test_delete_participation_not_found(self, client, admin_token):
        resp = client.delete(
            "/api/v1/participations/9999",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 404