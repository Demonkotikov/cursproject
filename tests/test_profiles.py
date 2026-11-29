from tests.conftest import auth_header
from app.models.role import Role


class TestProfileMe:

    def test_read_me(self, client, admin_token):
        resp = client.get(
            "/api/v1/profiles/me", headers=auth_header(admin_token)
        )
        assert resp.status_code == 200
        assert resp.json()["email"] == "admin@test.com"

    def test_update_me(self, client, student_token):
        resp = client.patch(
            "/api/v1/profiles/me",
            json={"last_name": "Новофамилиев"},
            headers=auth_header(student_token),
        )
        assert resp.status_code == 200
        assert resp.json()["last_name"] == "Новофамилиев"


class TestProfileAdmin:

    def test_admin_create_teacher(self, client, db, admin_token, seed_roles):
        teacher_role = db.query(Role).filter(Role.name == "teacher").first()
        resp = client.post(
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

    def test_admin_cannot_delete_self(self, client, admin_token):
        me = client.get(
            "/api/v1/profiles/me", headers=auth_header(admin_token)
        ).json()
        resp = client.delete(
            f"/api/v1/profiles/{me['id']}",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 400

class TestProfileAdmin:

    def test_get_profile_by_id(self, client, db, admin_token, seed_roles):
        from app.models.profile import Profile
        me = db.query(Profile).filter(Profile.email == "admin@test.com").first()
        resp = client.get(
            f"/api/v1/profiles/{me.id}",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 200
        assert resp.json()["email"] == "admin@test.com"

    def test_get_profile_not_found(self, client, admin_token):
        resp = client.get(
            "/api/v1/profiles/9999",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 404

    def test_update_profile_admin(self, client, db, admin_token, seed_roles):
        from app.models.profile import Profile
        student = db.query(Profile).filter(Profile.email == "student@test.com").first()
        if not student:
            # создадим студента через фикстуру seed_roles + прямой insert
            from app.core.security import get_password_hash
            from app.models.role import Role
            student_role = db.query(Role).filter(Role.name == "student").first()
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
            db.commit()
            db.refresh(student)

        resp = client.patch(
            f"/api/v1/profiles/{student.id}",
            json={"last_name": "Новофамилиев"},
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 200
        assert resp.json()["last_name"] == "Новофамилиев"

    def test_delete_profile_admin(self, client, db, admin_token, seed_roles):
        from app.models.profile import Profile
        from app.models.role import Role
        from app.core.security import get_password_hash
        student_role = db.query(Role).filter(Role.name == "student").first()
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
        db.commit()
        db.refresh(victim)

        resp = client.delete(
            f"/api/v1/profiles/{victim.id}",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 204

    def test_delete_profile_not_found(self, client, admin_token):
        resp = client.delete(
            "/api/v1/profiles/9999",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 404