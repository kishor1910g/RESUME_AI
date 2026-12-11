"""Job management tests.  Run:  python -m unittest discover tests -v"""
import unittest

from common import AppTest

from text_utils import split_skills

GOOD_JOB = {
    "title": "Junior Python Developer",
    "description": "Build and maintain Flask web applications with SQL.",
    "required_skills": "Python, Flask, python,  SQL",
    "preferred_skills": "Git",
    "min_experience": "1",
    "education": "B.Tech",
}


class JobTests(AppTest):
    def test_tables_created(self):
        names = {r[0] for r in self.rows(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        self.assertTrue({"jobs", "resumes", "evaluations", "activity"} <= names)

    def test_pages_open(self):
        for url in ("/", "/jobs", "/jobs/new"):
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_split_skills_removes_duplicates(self):
        self.assertEqual(split_skills("Python, python;\nSQL,"),
                         ["Python", "SQL"])

    def test_create_job(self):
        response = self.post("/jobs/new", **GOOD_JOB)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.rows("SELECT required_skills FROM jobs"),
                         [("Python, Flask, SQL",)])
        self.assertIn(b"Junior Python Developer", self.client.get("/").data)

    def test_invalid_job_is_rejected(self):
        for change in ({"title": ""}, {"required_skills": " , "},
                       {"min_experience": "nan"}, {"min_experience": "-1"},
                       {"preferred_skills": "python"}):
            response = self.post("/jobs/new", **{**GOOD_JOB, **change})
            self.assertEqual(response.status_code, 200, change)
        self.assertEqual(self.rows("SELECT COUNT(*) FROM jobs"), [(0,)])

    def test_edit_and_delete(self):
        self.post("/jobs/new", **GOOD_JOB)
        self.post("/jobs/1/edit", **{**GOOD_JOB, "title": "Backend Intern"})
        self.assertEqual(self.rows("SELECT title FROM jobs"),
                         [("Backend Intern",)])
        self.post("/jobs/1/delete")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM jobs"), [(0,)])

    def test_missing_token_blocked(self):
        response = self.client.post("/jobs/new", data=GOOD_JOB)
        self.assertEqual(response.status_code, 400)

    def test_html_is_escaped(self):
        self.post("/jobs/new", **{**GOOD_JOB, "title": "<script>x</script>"})
        self.assertNotIn(b"<script>x</script>", self.client.get("/jobs").data)

    def test_unknown_job(self):
        self.assertEqual(self.client.get("/jobs/999").status_code, 404)


if __name__ == "__main__":
    unittest.main()
