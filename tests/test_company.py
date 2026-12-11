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
