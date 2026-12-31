import io
import unittest

from common import AppTest, STRONG, docx_bytes

VACANCY = {"title": "Backend Developer", "salary": "4 to 6 lakh a year",
           "description": "Build and maintain services written in Python.",
           "required_skills": "Python, SQL, Docker", "min_experience": "0",
           "positions": "3"}


class InboxTests(AppTest):
    def setUp(self):
        super().setUp()
        self.boss = self.new_client("company", "boss@example.com",
                                    company_id="2")
        self.send(self.boss, "/company/vacancies", **VACANCY)
        self.person = self.applicant("a@example.com", STRONG)
        self.send(self.person, "/apply/1")
        self.hr = self.new_client("recruiter", "r2@example.com",
                                  company_id="2")
        self.ev = self.rows("SELECT id FROM evaluations")[0][0]

    def send(self, client, url, **data):
        return client.post(url, data={"csrf_token": "test-token", **data})

    def applicant(self, email, text, **extra):
        client = self.new_client("applicant", email, **extra)
        self.send(client, "/me/resume",
                  resume=(io.BytesIO(docx_bytes(text)), "me.docx"))
        return client

    def test_select_and_talk(self):
        self.assertIn(b"Your inbox is empty", self.person.get("/messages").data)
        self.assertEqual(self.person.get(f"/messages/{self.ev}").status_code, 404)
        page = self.hr.get("/jobs/1/results").data
        for text in (b"Select for interview", b"Matched:", b"Missing:",
                     b"Why #1:", b"Docker"):
            self.assertIn(text, page)
        self.send(self.hr, f"/candidates/{self.ev}/select", back="results")
        self.send(self.hr, f"/candidates/{self.ev}/select", back="results")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM messages"), [(1,)])
        self.assertIn(b"1 new message", self.person.get("/me").data)
        self.assertIn(b"Selected for interview", self.person.get("/messages").data)
        self.assertIn(b"selected you for an interview",
                      self.person.get(f"/messages/{self.ev}").data)
        self.assertNotIn(b"new message", self.person.get("/me").data)
        self.send(self.hr, f"/candidates/{self.ev}/message",
                  body="Come at 10 am <b>sharp</b>")
        self.assertIn(b"1 new message", self.person.get("/me").data)
        page = self.person.get(f"/messages/{self.ev}").data
        self.assertIn(b"Come at 10 am &lt;b&gt;", page)
        self.send(self.person, f"/messages/{self.ev}/reply", body="I will come")
        self.assertIn(b"New reply", self.hr.get("/jobs/1/results").data)
        self.assertIn(b"I will come", self.hr.get(f"/candidates/{self.ev}").data)

    def test_empty_and_long_messages_are_refused(self):
        for body in ("  ", "x" * 1001):
            self.send(self.hr, f"/candidates/{self.ev}/message", body=body)
        self.assertEqual(self.rows("SELECT COUNT(*) FROM notes"), [(0,)])

    def test_others_are_kept_out(self):
        self.send(self.hr, f"/candidates/{self.ev}/message", body="Hello")
        other_hr = self.new_client("recruiter", "r3@example.com", company_id="3")
        stranger = self.applicant("b@example.com", STRONG + "More")
        for client, url, code in (
                (other_hr, f"/candidates/{self.ev}/select", 404),
                (other_hr, f"/candidates/{self.ev}/message", 404),
                (self.boss, f"/candidates/{self.ev}/message", 403),
                (stranger, f"/candidates/{self.ev}/message", 403),
                (stranger, f"/messages/{self.ev}/reply", 404)):
            self.assertEqual(self.send(client, url, body="x").status_code, code)
        self.assertEqual(stranger.get(f"/messages/{self.ev}").status_code, 404)
        self.assertEqual(self.hr.get("/messages").status_code, 403)

    def test_uploaded_resume_without_account(self):
        self.send(self.hr, "/jobs/1/upload-one", resume=(
            io.BytesIO(docx_bytes(STRONG.replace("Asha", "Mala"))), "m.docx"))
        ev = self.rows("SELECT MAX(id) FROM evaluations")[0][0]
        page = self.hr.post(f"/candidates/{ev}/select", data={
            "csrf_token": "test-token"}, follow_redirects=True).data
        self.assertIn(b"no account here", page)
        self.send(self.hr, f"/candidates/{ev}/message", body="Hi")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM messages"), [(0,)])
        self.assertEqual(self.rows("SELECT COUNT(*) FROM notes"), [(0,)])

    def test_pool_person_is_told_why(self):
        self.applicant("c@example.com", STRONG + "Pool", consent="1")
        self.hr.get("/jobs/1/results")
        ev = self.rows("SELECT id FROM evaluations WHERE source='pool'")[0][0]
        self.send(self.hr, f"/candidates/{ev}/select")
        self.assertIn("shared list", self.rows("SELECT body FROM messages")[0][0])

    def test_hidden_names_stay_hidden(self):
        self.send(self.hr, "/blind", back="/")
        self.send(self.hr, f"/candidates/{self.ev}/select")
        page = self.hr.get(f"/candidates/{self.ev}").data
        self.assertNotIn(b"Test Person", page)
        self.assertNotIn(b"a@example.com", page)

    def test_resume_check_is_private(self):
        fresh = self.applicant("d@example.com", STRONG + "Check")
        page = fresh.get("/check/1").data
        for text in (b"Docker is asked for", b"up to 20 points", b"Python"):
            self.assertIn(text, page)
        self.assertEqual(self.rows("SELECT COUNT(*) FROM evaluations"), [(1,)])
        self.assertEqual(self.hr.get("/check/1").status_code, 403)
        # the same score the recruiter sees after applying
        import re
        shown = re.search(r'data-overall="([\d.]+)"', page.decode())[1]
        self.send(fresh, "/apply/1")
        self.assertEqual(self.rows("SELECT overall_score FROM evaluations "
                                   "ORDER BY id DESC")[0][0], float(shown))
        nobody = self.new_client("applicant", "e@example.com")
        self.assertEqual(nobody.get("/check/1").status_code, 302)

    def test_company_details(self):
        page = self.person.get("/companies/2").data
        self.assertIn(b"1968", page)
        self.assertIn(b"not sent by the company", page)
        self.assertIn(b"4 to 6 lakh a year", page)
        bad = self.send(self.boss, "/company/profile",
                        website="javascript:alert(1)")
        self.assertIn(b"Website must look like", bad.data)
        self.send(self.boss, "/company/profile", website="www.tcs.com",
                  locations="Mumbai, Chennai", hiring="Online test\nInterview",
                  employees="Over 1000", description="Our own words")
        page = self.person.get("/companies/2").data
        for text in (b"Our own words", b'href="https://www.tcs.com"',
                     b"<li>Online test</li>", b"Over 1000", b"Main locations",
                     b"Shared by the company, except the founding year"):
            self.assertIn(text, page)


if __name__ == "__main__":
    unittest.main()
