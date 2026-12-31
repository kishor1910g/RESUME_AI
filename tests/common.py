"""Shared set-up for the tests (a throw-away database for each test)."""
import io
import os
import sqlite3
import sys
import tempfile
import unittest

import docx

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app  # noqa: E402
from ai_engine.semantic_matcher import SemanticMatcher  # noqa: E402

JOB = {"title": "Junior Python Developer",
       "description": "Build Flask web applications with SQL and Git.",
       "required_skills": "Python, Flask, SQL", "preferred_skills": "Git",
       "min_experience": "1", "education": "Bachelor's degree"}

STRONG = ("Asha Verman\nasha@example.com | +91 90000 00000\nSKILLS\n"
          "Python, Flask, SQL, Git\nEDUCATION\nB.Tech Computer Science\n"
          "EXPERIENCE\nDeveloper, Jan 2023 - Jan 2025\nBuilt Flask web apps.\n")
WEAK = ("Devi Kumaran\ndevi@example.com\nSKILLS\nHTML, CSS, Figma\n"
        "EDUCATION\nDiploma in Design\nPROJECTS\nPortfolio website design.\n")


def docx_bytes(text):
    buffer = io.BytesIO()
    document = docx.Document()
    for line in text.splitlines():
        document.add_paragraph(line)
    document.save(buffer)
    return buffer.getvalue()


class AppTest(unittest.TestCase):
    seed_jobs = False

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.folder.name, "test.db")
        self.uploads = os.path.join(self.folder.name, "uploads")
        self.app = create_app({
            "TESTING": True, "DATABASE": self.db_path,
            "UPLOAD_FOLDER": self.uploads,
            "REPORT_FOLDER": os.path.join(self.folder.name, "reports"),
            "SEED_JOBS": self.seed_jobs, "SITE_CODE": "invite-123",
            "SIGNUP_LIMIT": 1000, "APPLY_LIMIT": 1000,
            "MATCHER": SemanticMatcher(use_model=False)})
        self.client = self.app.test_client()
        with self.client.session_transaction() as session:
            session["csrf_token"] = "test-token"
        self.sign_up("recruiter", "hr@example.com", company_id=1)

    def tearDown(self):
        self.folder.cleanup()

    def post(self, url, **data):
        return self.client.post(url, data={"csrf_token": "test-token", **data})

    def refresh_token(self, client):
        with client.session_transaction() as session:
            session["csrf_token"] = "test-token"

    def sign_up(self, role, email, client=None, **extra):
        client = client or self.client
        company = extra.pop("company_id", None) if role == "recruiter" else None
        if role == "company":
            extra.setdefault("code", "invite-123")
        if company:  # recruiters join by company code
            extra["company_code"] = f"TEST000{company}"
            db = sqlite3.connect(self.db_path)
            db.execute("UPDATE companies SET join_code = ? WHERE id = ?",
                       (extra["company_code"], company))
            db.commit()
            db.close()
        client.post(f"/register/{role}", data={
            "csrf_token": "test-token", "name": "Test Person", "email": email,
            "password": "long-password", **extra})
        if role == "recruiter":  # the company would approve them; skip that here
            db = sqlite3.connect(self.db_path)
            db.execute("UPDATE users SET approved = 1 WHERE email = ?", (email,))
            db.commit()
            db.close()
        self.refresh_token(client)
        return client

    def new_client(self, role, email, **extra):
        client = self.app.test_client()
        self.refresh_token(client)
        return self.sign_up(role, email, client, **extra)

    def add_job(self, **changes):
        return self.post("/jobs/new", **{**JOB, **changes})

    def upload(self, name, content, job=1):
        return self.post(f"/jobs/{job}/upload-one",
                         resume=(io.BytesIO(content), name)).get_json()

    def rows(self, sql):
        connection = sqlite3.connect(self.db_path)
        try:
            return connection.execute(sql).fetchall()
        finally:
            connection.close()
