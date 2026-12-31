import io
import os
import unittest

import docx
import pymupdf
from PIL import Image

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

    def photo(self, size=(300, 500)):
        out = io.BytesIO()
        Image.new("RGB", size, "teal").save(out, "PNG")
        out.seek(0)
        return out

    def test_every_design_reads_back_correctly(self):
        """Two columns must not be mixed up, in either file type."""
        import resume_builder
        from ai_engine import resume_parser as parser
        for design in resume_builder.DESIGNS:
            data = {**resume_builder.DEMO, "design": design}
            for make, kind in ((resume_builder.make_pdf, ".pdf"),
                               (resume_builder.make_docx, ".docx")):
                path = os.path.join(self.folder.name, design + kind)
                with open(path, "wb") as handle:
                    handle.write(make(data))
                text = parser.extract_text(path, kind)
                found = parser.split_sections(text)
                with self.subTest(design=design, kind=kind):
                    self.assertEqual(parser.find_name(text), "Kishore G")
                    self.assertEqual(parser.find_email(text), data["email"])
                    skills = " ".join(found["skills"])
                    for word in resume_builder.words(data["skills"]):
                        self.assertIn(word, skills)
                    self.assertNotIn("hackathon", skills)
                    self.assertEqual(parser.experience_years(text, found), 0.4)

    def test_design_choice_and_optional_photo(self):
        page = self.client.get("/me/build").data
        self.assertEqual(page.count(b'name="design"'), 6)
        self.assertNotIn(b"keep_photo", page)
        plain = self.post(action="pdf", design="navy")
        self.assertEqual(plain.status_code, 200)
        shown = self.post(action="preview", design="navy",
                          photo=(self.photo(), "me.png"))
        self.assertIn("inline", shown.headers["Content-Disposition"])

        def pictures(response):
            page = pymupdf.open(stream=response.data, filetype="pdf")[0]
            return max(i[2] for i in page.get_images())  # symbols are small
        self.assertLess(pictures(plain), 200)
        self.assertGreater(pictures(shown), 200)
        page = self.client.get("/me/build").data
        self.assertIn(b"keep_photo", page)
        self.assertRegex(page, rb'value="navy" checked')
        kept = self.post(action="pdf", design="green", keep_photo="1")
        self.assertGreater(pictures(kept), 200)
        self.post(action="draft")  # box not ticked: the photo is removed
        self.assertNotIn(b"keep_photo", self.client.get("/me/build").data)

    def test_bad_photo_and_unknown_design(self):
        page = self.post(action="pdf", photo=(io.BytesIO(b"not a picture"), "x.png"))
        self.assertIn(b"must be a JPG", page.data)
        self.assertEqual(self.post(action="pdf", design="../x").mimetype,
                         "application/pdf")

    def test_photo_does_not_change_the_words_that_are_scored(self):
        import resume_builder
        import resume_photo
        from werkzeug.datastructures import FileStorage
        stored, _ = resume_photo.read(FileStorage(self.photo(), filename="a.png"))
        texts = [pymupdf.open(stream=resume_builder.make_pdf(
            {**resume_builder.DEMO, "photo": p}), filetype="pdf")[0].get_text().split()
            for p in ("", stored)]
        self.assertEqual(*map(sorted, texts))

    def test_missing_details_and_other_roles(self):
        page = self.post(action="pdf", email="bad", skills="").data
        self.assertIn(b"valid email", page)
        self.assertIn(b"List your skills", page)
        self.assertEqual(self.client.get("/me/build").status_code, 200)
        recruiter = self.new_client("recruiter", "r@example.com")
        self.assertIn(recruiter.get("/me/build").status_code, (302, 403))


if __name__ == "__main__":
    unittest.main()
