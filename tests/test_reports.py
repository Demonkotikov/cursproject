from tests.conftest import auth_header


class TestReports:

    async def test_olympiads_excel_admin(self, client, db, admin_token, seed_roles):
        await client.post(
            "/api/v1/olympiads/",
            json={"title": "Тестовая", "start_date": "2026-01-01", "end_date": "2026-01-10"},
            headers=auth_header(admin_token),
        )
        resp = await client.get("/api/v1/reports/olympiads.xlsx", headers=auth_header(admin_token))
        assert resp.status_code == 200
        assert "spreadsheetml" in resp.headers.get("content-type", "")

    async def test_olympiads_word_admin(self, client, admin_token, seed_roles):
        resp = await client.get("/api/v1/reports/olympiads.docx", headers=auth_header(admin_token))
        assert resp.status_code == 200
        assert "wordprocessingml" in resp.headers.get("content-type", "")

    async def test_participations_excel_admin(self, client, admin_token, seed_roles):
        resp = await client.get("/api/v1/reports/participations.xlsx", headers=auth_header(admin_token))
        assert resp.status_code == 200

    async def test_reports_forbidden_student(self, client, student_token, seed_roles):
        resp = await client.get("/api/v1/reports/olympiads.xlsx", headers=auth_header(student_token))
        assert resp.status_code == 403

    async def test_reports_no_token(self, client):
        resp = await client.get("/api/v1/reports/olympiads.xlsx")
        assert resp.status_code in (401, 403)