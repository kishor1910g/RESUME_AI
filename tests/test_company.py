import io
import unittest

from common import AppTest, STRONG, WEAK, docx_bytes

VACANCY = {"title": "Backend Developer",
           "description": "Build and maintain services written in Python.",
           "required_skills": "Python, SQL", "min_experience": "0",
           "positions": "3"}


class CompanyTests(AppTest):
    def setUp(self):
        super().setUp()
        self.boss = self.new_client("company", "boss@example.com",
                                    company_id="2")

    def send(self, client, url, **data):
        return client.post(url, data={"csrf_token": "test-token", **data})

    def person(self, email, text, consent=False):
        extra = {"consent": "1"} if consent else {}
        client = self.new_client("applicant", email, **extra)
        self.send(client, "/me/resume",
                  resume=(io.BytesIO(docx_bytes(text)), "me.docx"))
        return client

    def test_vacancy_and_applicants_only(self):
        self.send(self.boss, "/company/vacancies", **VACANCY)
        self.assertEqual(self.rows("SELECT company_id, positions FROM jobs"),
                         [(2, 3)])
        applier = self.person("a@example.com", WEAK + "A\n")
        self.person("p@example.com", STRONG + "P\n", consent=True)
        self.send(applier, "/apply/1")
        page = self.boss.get("/company/jobs/1")
        self.assertIn(b"3 positions", page.data)
        self.assertIn(b"1 applicant ", page.data)
        evaluation = self.rows("SELECT id FROM evaluations")[0][0]
        seen = self.boss.get(f"/candidates/{evaluation}")
        self.assertEqual(seen.status_code, 200)
        self.assertNotIn(b"review_status", seen.data)
        self.assertEqual(
            self.boss.get(f"/candidates/{evaluation}/resume").status_code, 200)
        self.assertEqual(self.send(self.boss, f"/candidates/{evaluation}",
                                   review_status="Shortlisted").status_code, 403)

    def test_other_companies_are_shut_out(self):
        self.send(self.boss, "/company/vacancies", **VACANCY)
        applier = self.person("a@example.com", STRONG)
        self.send(applier, "/apply/1")
        other = self.new_client("company", "other@example.com",
                                company_id="3")
        for url in ["/company/jobs/1", "/company/vacancies/1",
                    "/candidates/1", "/candidates/1/resume"]:
            self.assertEqual(other.get(url).status_code, 404, url)
        self.assertEqual(
            self.send(other, "/company/vacancies/1/close").status_code, 404)
        self.assertEqual(applier.get("/company/jobs/1").status_code, 403)
        self.assertEqual(self.boss.get("/jobs").status_code, 403)

    def test_closed_vacancy_takes_no_applications(self):
        self.send(self.boss, "/company/vacancies", **VACANCY)
        self.send(self.boss, "/company/vacancies/1/close")
        applier = self.person("a@example.com", STRONG)
        self.assertNotIn(b"Backend Developer",
                         applier.get("/companies/2").data)
        self.send(applier, "/apply/1")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM applications"), [(0,)])

    def test_registering_a_company_needs_the_official_code(self):
        self.new_client("company", "stranger@example.com", company_id="4",
                        code="guess")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM users WHERE email = "
                                   "'stranger@example.com'"), [(0,)])

    def test_profile_is_shown_to_applicants(self):
        self.send(self.boss, "/company/profile", founded="abc", growth="x")
        self.send(self.boss, "/company/profile", founded="2005",
                  growth="Opened a second office")
        applier = self.person("a@example.com", STRONG)
        page = applier.get("/companies/2").data
        self.assertIn(b"Opened a second office", page)
        self.assertIn(b"Shared by the company", page)
        self.send(self.boss, "/company/vacancies", **VACANCY)
        self.assertIn(b"Top hiring companies", applier.get("/companies").data)
        self.assertEqual(applier.get("/company/profile").status_code, 403)

    def test_restart_signs_everyone_out(self):
        from app import create_app
        first = create_app({"DATABASE": self.db_path, "TESTING": True})
        second = create_app({"DATABASE": self.db_path, "TESTING": True})
        self.assertNotEqual(first.config["SECRET_KEY"],
                            second.config["SECRET_KEY"])

    def test_website_name(self):
        from config import SITE_NAME
        self.assertEqual(SITE_NAME, "ResumeIQ")
        client = self.app.test_client()
        page = client.get("/login").data
        self.assertIn(b"| ResumeIQ</title>", page)
        self.assertNotIn(b"RESUME_AI", page)

    def test_day_and_dark_mode(self):
        client = self.app.test_client()
        page = client.get("/login").data
        self.assertIn(b'data-bs-theme="light"', page)
        self.assertRegex(page, rb'id="theme-style" href="[^"]*/style\.css')
        client.set_cookie("theme", "dark")
        page = client.get("/login").data
        self.assertIn(b'data-bs-theme="dark"', page)
        self.assertRegex(page, rb'id="theme-style" href="[^"]*/style-dark\.css')
        client.set_cookie("theme", "other")  # anything else is day mode
        self.assertIn(b'data-bs-theme="light"', client.get("/login").data)

    def test_demo_names(self):
        client = self.app.test_client()
        self.refresh_token(client)
        self.send(client, "/demo-login/recruiter")
        self.assertNotIn(b"Kishore", client.get("/").data)
        applicant = self.app.test_client()
        self.refresh_token(applicant)
        self.send(applicant, "/demo-login/applicant")
        self.assertIn(b"Hello, Kishore G", applicant.get("/me").data)

    def test_wrong_tab_does_not_sign_in(self):
        client = self.app.test_client()
        self.refresh_token(client)
        page = self.send(client, "/login", email="boss@example.com",
                         password="long-password", role="applicant")
        self.assertIn(b"Use the Company tab", page.data)

    def test_stale_page_is_sent_home(self):
        client = self.app.test_client()
        response = client.post("/login", data={"csrf_token": "old"},
                               headers={"Accept": "text/html"})
        self.assertEqual(response.status_code, 302)


if __name__ == "__main__":
    unittest.main()


class ApprovalTests(AppTest):
    def test_new_recruiter_waits_for_company_approval(self):
        boss = self.new_client("company", "boss@example.com", company_id="2")
        db = __import__("sqlite3").connect(self.db_path)
        db.execute("UPDATE companies SET join_code = 'ABCD2345' WHERE id = 2")
        db.commit(); db.close()
        fresh = self.app.test_client()
        self.refresh_token(fresh)
        fresh.post("/register/recruiter", data={
            "csrf_token": "test-token", "name": "New Hire",
            "email": "new@example.com", "password": "long-password",
            "company_code": "ABCD2345"})
        self.refresh_token(fresh)
        self.assertEqual(self.rows(
            "SELECT approved FROM users WHERE email='new@example.com'"), [(0,)])
        page = fresh.get("/jobs")
        self.assertIn(b"Waiting for approval", page.data)
        self.assertEqual(fresh.get("/").status_code, 200)
        self.assertIn(b"Waiting for approval", fresh.get("/").data)
        self.assertIn(b"New Hire", boss.get("/company").data)
        uid = self.rows("SELECT id FROM users WHERE email='new@example.com'")[0][0]
        boss.post(f"/company/recruiters/{uid}/approve",
                  data={"csrf_token": "test-token"})
        self.assertEqual(self.rows(
            "SELECT approved FROM users WHERE id=%d" % uid), [(1,)])
        self.assertNotIn(b"Waiting for approval", fresh.get("/jobs").data)

    def test_other_company_cannot_approve(self):
        self.new_client("company", "boss@example.com", company_id="2")
        other = self.new_client("company", "other@example.com", company_id="3")
        db = __import__("sqlite3").connect(self.db_path)
        db.execute("INSERT INTO users (email,name,password_hash,role,company_id,approved)"
                   " VALUES ('x@e.com','X','h','recruiter',2,0)")
        db.commit(); db.close()
        uid = self.rows("SELECT id FROM users WHERE email='x@e.com'")[0][0]
        r = other.post(f"/company/recruiters/{uid}/approve",
                       data={"csrf_token": "test-token"})
        self.assertEqual(r.status_code, 404)

    def test_apply_limit_and_signup_limit(self):
        self.app.config["APPLY_LIMIT"] = 2
        boss = self.new_client("company", "boss@example.com", company_id="2")
        for i in range(3):
            boss.post("/company/vacancies", data={
                "csrf_token": "test-token", "title": f"Job {i} dev",
                "description": "Build and maintain services in Python.",
                "required_skills": "Python", "min_experience": "0",
                "positions": "1"})
        a = self.new_client("applicant", "a@example.com")
        a.post("/me/resume", data={"csrf_token": "test-token", "resume": (
            io.BytesIO(docx_bytes(STRONG)), "me.docx")})
        for j in (1, 2, 3):
            a.post(f"/apply/{j}", data={"csrf_token": "test-token"})
        self.assertEqual(self.rows("SELECT COUNT(*) FROM applications"), [(2,)])
        self.app.config["SIGNUP_LIMIT"] = 1
        c = self.app.test_client(); self.refresh_token(c)
        c.post("/register/applicant", data={"csrf_token": "test-token",
               "name": "P One", "email": "p1@example.com", "password": "long-password"})
        c2 = self.app.test_client(); self.refresh_token(c2)
        r = c2.post("/register/applicant", data={"csrf_token": "test-token",
               "name": "P Two", "email": "p2@example.com", "password": "long-password"})
        self.assertEqual(r.status_code, 429)


class ShortlistMailTests(AppTest):
    def test_shortlist_sends_one_message(self):
        boss = self.new_client("company", "boss@example.com", company_id="2")
        boss.post("/company/vacancies", data={
            "csrf_token": "test-token", "title": "Backend Developer",
            "description": "Build and maintain services in Python.",
            "required_skills": "Python, SQL", "min_experience": "0",
            "positions": "1"})
        a = self.new_client("applicant", "a@example.com")
        a.post("/me/resume", data={"csrf_token": "test-token", "resume": (
            io.BytesIO(docx_bytes(STRONG)), "me.docx")})
        a.post("/apply/1", data={"csrf_token": "test-token"})
        ev = self.rows("SELECT id FROM evaluations")[0][0]
        rec = self.new_client("recruiter", "r2@example.com", company_id="2")
        def save(status):
            return rec.post(f"/candidates/{ev}", data={
                "csrf_token": "test-token", "review_status": status,
                "notes": ""})
        self.assertEqual(self.rows("SELECT COUNT(*) FROM messages"), [(0,)])
        save("On hold")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM messages"), [(0,)])
        save("Shortlisted")
        save("Shortlisted")
        self.assertEqual(self.rows("SELECT to_email FROM messages"),
                         [("a@example.com",)])
        page = a.get(f"/messages/{ev}")
        self.assertIn(b"selected you for an interview", page.data)
