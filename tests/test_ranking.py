import sqlite3
"""Upload, scoring and the screens that show results."""
import io
import os
import unittest

from common import JOB, STRONG, WEAK, AppTest, docx_bytes

from ai_engine.ranking_engine import group_for, skill_score


class ScreeningTests(AppTest):
    def two_candidates(self):
        self.add_job()
        self.upload("strong.docx", docx_bytes(STRONG))
        self.upload("weak.docx", docx_bytes(WEAK))

    def test_formula(self):
        self.assertEqual(skill_score(2, 4, 0, 0), 50.0)
        self.assertEqual(skill_score(4, 4, 0, 2), 80.0)
        self.two_candidates()
        for skill, semantic, overall in self.rows(
                "SELECT skill_score, semantic_score, overall_score FROM evaluations"):
            self.assertAlmostEqual(overall, 0.6 * skill + 0.4 * semantic, delta=0.06)

    def test_stronger_resume_ranks_first(self):
        self.two_candidates()
        page = self.client.get("/jobs/1/results").data.decode()
        self.assertLess(page.index("Asha Verman"), page.index("Devi Kumaran"))

    def test_all_pages_and_downloads(self):
        self.two_candidates()
        for url in ("/", "/jobs/1", "/jobs/1/upload", "/jobs/1/results",
                    "/candidates/1", "/candidates/2", "/jobs/1/compare?c=1&c=2",
                    "/jobs/1/fairness"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        pdf = self.client.get("/jobs/1/report.pdf")
        self.assertTrue(pdf.data.startswith(b"%PDF"))
        self.assertIn(b"Asha Verman", self.client.get("/jobs/1/results.csv").data)
        self.assertEqual(self.client.get("/jobs/1/compare?c=1").status_code, 302)

    def test_bad_files_are_reported(self):
        self.add_job()
        for name, content in (("a.txt", b"hello"), ("b.pdf", b""),
                              ("c.pdf", b"not a pdf"), ("d.docx", b"PKjunk"),
                              ("e.pdf", b"%PDF" + b"0" * (10 * 1024 * 1024))):
            result = self.upload(name, content)
            self.assertEqual(result["status"], "error", name)
            self.assertTrue(result["message"])
        self.assertEqual(self.rows("SELECT COUNT(*) FROM evaluations"), [(0,)])
        self.assertIn(b"d.docx", self.client.get("/jobs/1/upload").data)

    def test_duplicates_and_second_job(self):
        content = docx_bytes(STRONG)
        self.add_job()
        self.add_job(title="Second job")
        self.assertEqual(self.upload("a.docx", content)["status"], "ok")
        self.assertEqual(self.upload("copy.docx", content)["status"], "skipped")
        self.assertEqual(self.upload("a.docx", content, job=2)["status"], "ok")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM resumes"), [(1,)])
        self.post("/jobs/1/delete")
        self.assertEqual(len(os.listdir(self.uploads)), 1)
        self.post("/jobs/2/delete")
        self.assertEqual(os.listdir(self.uploads), [])
        self.assertEqual(self.rows("SELECT COUNT(*) FROM resumes"), [(0,)])

    def test_all_or_none_of_the_required_skills(self):
        self.add_job(required_skills="Cobol")
        self.upload("a.docx", docx_bytes(STRONG))
        self.assertEqual(self.rows("SELECT skill_score FROM evaluations"), [(20.0,)])
        self.post("/jobs/1/edit", **{"title": "Dev", "description": "Python work " * 4,
                                    "required_skills": "Python, Flask",
                                    "preferred_skills": "", "min_experience": "0",
                                    "education": ""})
        self.assertEqual(self.rows("SELECT skill_score FROM evaluations"), [(100.0,)])

    def test_review_survives_rescore_and_blind_mode(self):
        self.two_candidates()
        self.post("/candidates/1", review_status="Shortlisted", notes="=2+2")
        self.post("/jobs/1/rescore")
        self.assertEqual(self.rows(
            "SELECT review_status, notes FROM evaluations WHERE id = 1"),
            [("Shortlisted", "=2+2")])
        self.assertIn(b"'=2+2", self.client.get("/jobs/1/results.csv").data)
        self.post("/blind", back="/jobs/1/results")
        for url in ("/", "/jobs/1/results", "/candidates/1",
                    "/jobs/1/compare?c=1&c=2", "/jobs/1/results.csv"):
            page = self.client.get(url).data
            for secret in (b"Asha", b"asha@", b"strong.docx"):
                self.assertNotIn(secret, page, url)

    def test_remove_candidate(self):
        self.two_candidates()
        self.post("/candidates/1/delete")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM resumes"), [(1,)])

    def test_batch_limit(self):
        self.add_job()
        files = [(io.BytesIO(b"x"), f"{i}.pdf") for i in range(101)]
        response = self.post("/jobs/1/upload", resumes=files)
        self.assertIn(b"at most 100", response.data)

    def test_unsafe_file_name(self):
        self.add_job()
        result = self.upload("../../evil.docx", docx_bytes(STRONG))
        self.assertEqual(result["file"], "evil.docx")


class AchievementTests(AppTest):
    def test_achievements_change_ranking_and_group(self):
        text = docx_bytes(STRONG + "ACHIEVEMENTS\nWon a national hackathon.\n")
        self.post("/jobs/new", **{**JOB, "wanted_achievements": ["hackathon", "bogus"]})
        self.assertEqual(self.rows("SELECT wanted_achievements FROM jobs"),
                         [("hackathon",)])
        self.upload("plain.docx", docx_bytes(STRONG))
        self.upload("winner.docx", text)
        scores = self.rows("SELECT overall_score FROM evaluations ORDER BY id")
        self.assertGreater(scores[1][0], scores[0][0] + 10)
        self.assertIn(b"Hackathon", self.client.get("/candidates/2").data)

    def test_groups(self):
        self.assertEqual(group_for(70, 90), "strong")
        self.assertEqual(group_for(50, 90), "possible")
        self.assertEqual(group_for(80, 40), "low")

    def test_demo_button(self):
        self.assertEqual(self.post("/demo").status_code, 302)
        self.post("/demo")  # a second click adds nothing
        self.assertEqual(self.rows("SELECT COUNT(*) FROM evaluations"), [(20,)])
        page = self.client.get("/jobs/1/results").data
        for group in (b"Strong match", b"Low match"):
            self.assertIn(group, page)
        for url in ("/", "/how-it-works", "/jobs/new", "/jobs/1/edit"):
            self.assertEqual(self.client.get(url).status_code, 200, url)


class PortalTests(AppTest):
    def applicant(self, email="app@example.com", consent=True):
        extra = {"consent": "1"} if consent else {}
        return self.new_client("applicant", email, **extra)

    def send(self, client, url, **data):
        return client.post(url, data={"csrf_token": "test-token", **data})

    def give_resume(self, client, text=STRONG):
        return self.send(client, "/me/resume",
                         resume=(io.BytesIO(docx_bytes(text)), "me.docx"))

    def test_apply_puts_resume_on_top(self):
        self.add_job()
        self.upload("weak.docx", docx_bytes(WEAK))
        pool = self.applicant("pool@example.com")
        self.give_resume(pool, STRONG + "Pool person\n")
        applier = self.applicant("apply@example.com", consent=False)
        self.give_resume(applier, WEAK + "Applicant\n")
        self.send(applier, "/apply/1")
        page = self.client.get("/jobs/1/results").data.decode()
        self.assertIn("Sent to your company (2)", page)
        self.assertIn("From the common resume pool (1)", page)
        self.assertEqual(self.rows("SELECT source FROM evaluations ORDER BY id"),
                         [("direct",), ("direct",), ("pool",)])
        self.assertIn(b"Applications received", self.client.get("/").data)

    def test_no_consent_stays_private(self):
        self.add_job()
        quiet = self.applicant(consent=False)
        self.give_resume(quiet)
        self.client.get("/jobs/1/results")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM evaluations"), [(0,)])
        self.send(quiet, "/me/consent", consent="1")
        self.client.get("/jobs/1/results")
        self.assertEqual(self.rows("SELECT source FROM evaluations"), [("pool",)])
        self.send(quiet, "/me/consent")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM evaluations"), [(0,)])

    def test_status_replace_and_remove(self):
        self.add_job()
        person = self.applicant(consent=False)
        self.give_resume(person)
        self.send(person, "/apply/1")
        self.post("/candidates/1", review_status="Shortlisted", notes="secret note")
        page = person.get("/me").data
        self.assertIn(b"Selected for interview", page)
        self.assertNotIn(b"secret note", page)
        self.give_resume(person, WEAK)
        self.assertEqual(self.rows("SELECT review_status, notes FROM evaluations"),
                         [("Shortlisted", "secret note")])
        self.assertEqual(len(os.listdir(self.uploads)), 1)
        self.send(person, "/me/resume/remove")
        self.assertEqual(os.listdir(self.uploads), [])
        self.assertEqual(self.rows("SELECT COUNT(*) FROM applications"), [(0,)])

    def test_resume_is_shown_only_to_its_company(self):
        self.add_job()
        self.upload("strong.docx", docx_bytes(STRONG))
        self.assertIn(b"asha@example.com", self.client.get("/candidates/1").data)
        file = self.client.get("/candidates/1/resume")
        self.assertEqual(file.status_code, 200)
        self.assertIn("attachment", file.headers["Content-Disposition"])
        file.close()
        other = self.new_client("recruiter", "other@example.com", company_id=2)
        self.assertEqual(other.get("/candidates/1/resume").status_code, 404)
        self.assertEqual(self.app.test_client().get(
            "/candidates/1/resume").status_code, 302)
        self.post("/blind")
        page = self.client.get("/candidates/1").data
        self.assertNotIn(b"Asha", page)
        self.assertNotIn(b"asha@example.com", page)
        self.assertEqual(self.client.get("/candidates/1/resume").status_code, 404)

    def test_pdf_resume_shows_as_pictures(self):
        import sample_data
        self.add_job()
        self.upload("cv.pdf", sample_data.pdf_bytes(STRONG))
        picture = self.client.get("/candidates/1/resume/page/1")
        self.assertEqual(picture.mimetype, "image/png")
        self.assertEqual(
            self.client.get("/candidates/1/resume/page/2").status_code, 404)
        self.assertIn(b"/resume/page/1", self.client.get("/candidates/1").data)
        other = self.new_client("recruiter", "other@example.com", company_id=2)
        self.assertEqual(
            other.get("/candidates/1/resume/page/1").status_code, 404)

    def test_help_assistant_and_symbols(self):
        page = self.client.get("/").data
        self.assertIn(b'id="chat-form"', page)
        self.assertIn(b"How is the score worked out?", page)
        self.assertIn(b'class="icon"', page)
        script = self.client.get("/static/js/helpbot.js")
        self.assertNotIn(b"innerHTML", script.data)
        self.assertNotIn(b"fetch(", script.data)
        script.close()

    def test_companies_cannot_see_each_other(self):
        self.add_job()
        self.upload("strong.docx", docx_bytes(STRONG))
        other = self.new_client("recruiter", "other@example.com", company_id=2)
        for url in ("/jobs/1", "/jobs/1/results", "/jobs/1/report.pdf",
                    "/jobs/1/results.csv", "/candidates/1", "/jobs/1/upload"):
            self.assertEqual(other.get(url).status_code, 404, url)
        self.assertEqual(self.send(other, "/jobs/1/delete").status_code, 404)
        for url in ("/", "/jobs"):
            self.assertNotIn(b"Asha", other.get(url).data)
            self.assertNotIn(b"Junior Python", other.get(url).data)

    def test_roles_and_signed_out(self):
        person = self.applicant()
        for url in ("/jobs", "/jobs/new", "/jobs/1/results"):
            self.assertEqual(person.get(url).status_code, 403, url)
        self.assertEqual(self.client.get("/companies").status_code, 403)
        stranger = self.app.test_client()
        for url in ("/jobs", "/me", "/companies"):
            self.assertEqual(stranger.get(url).status_code, 302, url)

    def register_company(self, email, **data):
        client = self.app.test_client()
        self.refresh_token(client)
        self.sign_up("company", email, client, **data)
        return client

    def code_of(self, company):
        return self.rows(
            f"SELECT join_code FROM companies WHERE id = {company}")[0][0]

    def joined(self, email):
        return self.rows(
            f"SELECT company_id FROM users WHERE email = '{email}'")

    def test_company_code_controls_recruiters(self):
        boss = self.register_company("boss@example.com", company_id="2")
        code = self.code_of(2)
        self.assertEqual(len(code), 8)
        self.assertIn(code[:4].encode(), boss.get("/company").data)
        # A wrong code creates nothing; the right one joins that company only,
        # whatever else the form claims.
        self.new_client("recruiter", "no@example.com", company_code="WRONG234")
        self.assertEqual(self.joined("no@example.com"), [])
        staff = self.new_client("recruiter", "yes@example.com",
                                company_code=f"{code[:4]}-{code[4:]}".lower())
        self.assertEqual(self.joined("yes@example.com"), [(2,)])
        self.add_job()  # belongs to company 1
        self.assertEqual(staff.get("/jobs/1/results").status_code, 404)
        # The company account sees no resumes.
        for url in ("/jobs", "/jobs/1/results", "/me"):
            self.assertEqual(boss.get(url).status_code, 403, url)
        self.assertEqual(staff.get("/company").status_code, 403)
        # A new code replaces the old one; removal ends access.
        self.send(boss, "/company/new-code")
        self.assertNotEqual(self.code_of(2), code)
        self.new_client("recruiter", "late@example.com", company_code=code)
        self.assertEqual(self.joined("late@example.com"), [])
        person = self.rows(
            "SELECT id FROM users WHERE email='yes@example.com'")[0][0]
        self.send(boss, f"/company/recruiters/{person}/remove")
        self.assertEqual(staff.get("/jobs").status_code, 302)

    def test_a_company_is_registered_once(self):
        self.register_company("boss@example.com", company_id="2")
        self.register_company("copy@example.com", company_id="2")
        self.assertEqual(self.joined("copy@example.com"), [])
        other = self.register_company("third@example.com", company_id="3")
        mine = self.rows("SELECT id FROM users WHERE company_id = 1")[0][0]
        self.assertEqual(self.send(
            other, f"/company/recruiters/{mine}/remove").status_code, 404)

    def test_register_an_unlisted_company(self):
        new = dict(company_id="new", city="Madurai", sector="Technology")
        boss = self.register_company("a@example.com",
                                     company_name="Kiro Labs", **new)
        self.assertIn(b"Kiro Labs", boss.get("/company").data)
        self.register_company("b@example.com", company_name="zoho", **new)
        self.assertEqual(self.joined("b@example.com"), [])

    def test_demo_accounts_work_only_on_this_computer(self):
        far = {"REMOTE_ADDR": "192.168.1.20"}
        for role in ("company", "recruiter", "applicant"):
            client = self.app.test_client()
            self.refresh_token(client)
            form = dict(email=f"demo.{role}@example.com", password="demo1234")
            self.assertEqual(self.send(client, "/login", **form).status_code, 302)
            other = self.app.test_client()
            self.refresh_token(other)
            reply = other.post("/login", environ_base=far,
                               data={"csrf_token": "test-token", **form})
            self.assertEqual(reply.status_code, 200)
            self.assertNotIn(b"demo1234", reply.data)
        db = sqlite3.connect(self.db_path)  # drop the code the test setup made
        db.execute("UPDATE companies SET join_code = NULL WHERE id = 1")
        db.commit()
        db.close()
        self.assertIn(b"DEMO-2026", self.client.application.test_client().get("/login?role=recruiter").data)
        self.new_client("recruiter", "new@example.com", company_code="DEMO-2026")
        self.assertEqual(self.joined("new@example.com"), [(1,)])

    def test_remote_company_needs_site_code(self):
        far = {"REMOTE_ADDR": "192.168.1.20"}
        client = self.app.test_client()
        self.refresh_token(client)
        data = {"csrf_token": "test-token", "name": "Far Person",
                "email": "far@example.com", "password": "long-password",
                "company_id": "2"}
        client.post("/register/company", data=data, environ_base=far)
        self.assertEqual(self.joined("far@example.com"), [])
        for role in ("recruiter", "company"):
            self.assertEqual(client.post(
                f"/demo-login/{role}", data={"csrf_token": "test-token"},
                environ_base=far).status_code, 403)
        client.post("/register/company", environ_base=far,
                    data={**data, "code": "invite-123"})
        self.assertEqual(self.joined("far@example.com"), [(2,)])

    def test_login(self):
        client = self.app.test_client()
        self.refresh_token(client)
        self.send(client, "/login", email="hr@example.com", password="wrong")
        self.assertEqual(client.get("/jobs").status_code, 302)
        self.refresh_token(client)
        self.send(client, "/login", email="HR@example.com", password="long-password")
        self.assertEqual(client.get("/jobs").status_code, 200)
        self.assertNotIn("long-password", str(self.rows("SELECT * FROM users")))


    def test_login_pauses_after_five_wrong_passwords(self):
        client = self.app.test_client()
        for _ in range(5):
            self.refresh_token(client)
            self.send(client, "/login", email="hr@example.com", password="no")
        self.refresh_token(client)
        page = self.send(client, "/login", email="hr@example.com",
                         password="long-password")
        self.assertIn(b"Wait one minute", page.data)

    def test_daily_backup(self):
        import upkeep
        path = self.app.config["DATABASE"]
        copy = upkeep.backup(path)
        self.assertTrue(os.path.isfile(copy))
        self.assertEqual(upkeep.backup(path), copy)


class SeededPortalTests(AppTest):
    def test_cover_has_3d_scene_served_locally(self):
        client = self.app.test_client()
        self.assertIn(b'id="scene3d"', client.get("/").data)
        script = client.get("/static/js/scene3d.js")
        self.assertEqual(script.status_code, 200)
        self.assertNotIn(b"http", script.data)
        script.close()

    seed_jobs = True

    def test_fifty_companies_and_demo_accounts(self):
        self.assertEqual(self.rows("SELECT COUNT(*) FROM companies"), [(119,)])
        client = self.app.test_client()
        self.refresh_token(client)
        client.post("/demo-login/applicant", data={"csrf_token": "test-token"})
        self.refresh_token(client)
        for url in ("/me", "/companies", "/companies/1"):
            self.assertEqual(client.get(url).status_code, 200, url)
        self.assertIn(b"Kishore_G.pdf", client.get("/me").data)
        client.post("/apply/1", data={"csrf_token": "test-token"})
        self.assertEqual(self.rows("SELECT COUNT(*) FROM applications"), [(1,)])
        self.assertGreater(self.rows(
            "SELECT COUNT(DISTINCT sector) FROM companies")[0][0], 5)
        client.post("/companies/1/interest", data={"csrf_token": "test-token"})
        self.assertIn(b"1 interested", client.get("/companies").data)
        client.post("/companies/1/interest", data={"csrf_token": "test-token"})
        self.assertEqual(self.rows("SELECT COUNT(*) FROM interests"), [(0,)])

    def test_demo_recruiter_can_change_company(self):
        from portal import DEMO_COMPANIES
        client = self.app.test_client()
        self.refresh_token(client)
        page = client.get("/login?role=recruiter").data.decode()
        for name in DEMO_COMPANIES:
            self.assertIn(name, page)
            company = self.rows(f"SELECT id FROM companies WHERE name = '{name}'")[0][0]
            for role in ("recruiter", "company"):
                self.refresh_token(client)
                client.post(f"/demo-login/{role}", data={
                    "csrf_token": "test-token", "company_id": str(company)})
                self.assertEqual(self.rows(
                    f"SELECT company_id FROM users WHERE email = 'demo.{role}@example.com'"),
                    [(company,)])
                self.assertEqual(client.get("/", follow_redirects=True).status_code, 200)
            applied = self.rows(
                f"""SELECT COUNT(DISTINCT a.job_id), COUNT(*) FROM applications a
                    JOIN jobs j ON j.id = a.job_id WHERE j.company_id = {company}""")[0]
            self.assertGreaterEqual(applied[0], 3)  # every vacancy has people
            self.assertGreaterEqual(applied[1], 6)
        # another company's job stays closed to the one chosen now
        other = self.rows("SELECT id FROM jobs WHERE company_id = 1")[0][0]
        self.refresh_token(client)
        client.post("/demo-login/recruiter", data={
            "csrf_token": "test-token", "company_id": str(company)})
        self.assertIn(client.get(f"/jobs/{other}/results").status_code, (403, 404))
        # a company outside the list is ignored
        self.refresh_token(client)
        client.post("/demo-login/recruiter", data={
            "csrf_token": "test-token", "company_id": "60"})
        self.assertEqual(self.rows("SELECT company_id FROM users WHERE "
                                   "email = 'demo.recruiter@example.com'"), [(company,)])

    def test_company_details_and_logo_fallback(self):
        from company_info import ABOUT, slug
        names = [r[0] for r in self.rows("SELECT name FROM companies")]
        self.assertEqual(sorted(ABOUT), sorted(names))
        self.assertEqual(len({slug(n) for n in names}), 119)
        client = self.app.test_client()
        self.refresh_token(client)
        client.post("/demo-login/applicant", data={"csrf_token": "test-token"})
        page = client.get("/companies").data
        self.assertIn(b"logo-initials", page)
        self.assertIn(b"Online payments for businesses.", page)

    def test_non_tech_roles_can_be_ranked(self):
        job = self.rows("SELECT id, company_id FROM jobs "
                        "WHERE title = 'Staff Nurse' LIMIT 1")[0]
        nurse = self.new_client("recruiter", "ward@example.com",
                                company_id=job[1])
        nurse.post(f"/jobs/{job[0]}/upload-one", data={
            "csrf_token": "test-token",
            "resume": (io.BytesIO(docx_bytes(
                "Meena Raj\nSKILLS\nNursing, Patient Care, First Aid\n"
                "EDUCATION\nB.Sc Nursing\n")), "n.docx")})
        self.assertEqual(self.rows("SELECT skill_score FROM evaluations"),
                         [(90.0,)])


if __name__ == "__main__":
    unittest.main()
