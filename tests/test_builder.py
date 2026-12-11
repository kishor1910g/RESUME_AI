import io
import unittest

import docx
import pymupdf

from common import AppTest

FORM = {"name": "Kishore G", "email": "k@example.com", "skills": "Python, SQL",
        "education_degree_0": "B.Tech Robotics", "education_school_0": "Example College",
        "education_year_0": "2022 - 2026",
        "experience_role_0": "Intern", "experience_org_0": "Example Labs",
        "experience_period_0": "Jan 2025 - Jun 2025",
        "experience_details_0": "Built a Flask app\nWrote SQL reports",
        "achievements": "Won a hackathon", "certifications": "Python course"}


class BuilderTests(AppTest):
    def setUp(self):
        super().setUp()
        self.client = self.new_client("applicant", "a@example.com")

    def post(self, **extra):
        return self.client.post("/me/build", data={
            "csrf_token": "test-token", **FORM, **extra})

    def test_pdf_and_word_downloads(self):
        pdf = self.post(action="pdf")
        self.assertEqual(pdf.mimetype, "application/pdf")
        text = pymupdf.open(stream=pdf.data, filetype="pdf")[0].get_text()
        for word in ("Kishore G", "SKILLS", "EDUCATION", "Won a hackathon"):
            self.assertIn(word, text)
        word = self.post(action="docx")
        paragraphs = [p.text for p in docx.Document(io.BytesIO(word.data)).paragraphs]
        self.assertIn("EXPERIENCE", paragraphs)

    def test_demo_details_fill_the_form_and_make_a_resume(self):
        page = self.client.get("/me/build?demo=1").data
        for text in (b"Kishore G", b"B.Tech Robotics and AI", b"Resume screening web app",
                     b"Won first place in a college hackathon"):
            self.assertIn(text, page)
        # showing the demo does not overwrite the saved draft
        self.assertNotIn(b"Resume screening web app", self.client.get("/me/build").data)
        import resume_builder
        data, errors = resume_builder.read_form(
            {"name": resume_builder.DEMO["name"], "email": resume_builder.DEMO["email"],
             "skills": resume_builder.DEMO["skills"], "education_degree_0": "B.Tech"})
        self.assertEqual(errors, [])
        self.assertTrue(resume_builder.make_pdf(resume_builder.DEMO).startswith(b"%PDF"))

    def test_save_to_profile_makes_a_readable_resume(self):
        self.assertEqual(self.post(action="portal").status_code, 302)
        page = self.client.get("/me").data
        self.assertIn(b"Kishore_G_Resume.pdf", page)
        self.assertIn(b"Build your resume", page)

    def test_missing_details_and_other_roles(self):
        page = self.post(action="pdf", email="bad", skills="").data
        self.assertIn(b"valid email", page)
        self.assertIn(b"List your skills", page)
        self.assertEqual(self.client.get("/me/build").status_code, 200)
        recruiter = self.new_client("recruiter", "r@example.com")
        self.assertIn(recruiter.get("/me/build").status_code, (302, 403))


if __name__ == "__main__":
    unittest.main()
