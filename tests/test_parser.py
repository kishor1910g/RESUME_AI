"""Reading resumes and finding facts."""
import os
import tempfile
import unittest
from datetime import date

from common import STRONG, docx_bytes

import pymupdf
from ai_engine import resume_parser as parser
from ai_engine.skill_extractor import canonical, extract_skills, find_skill


class ParserTests(unittest.TestCase):
    def read(self, content, extension):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "x" + extension)
            with open(path, "wb") as handle:
                handle.write(content)
            return parser.extract_text(path, extension)

    def pdf(self, text):
        document = pymupdf.open()
        page = document.new_page()
        if text:
            page.insert_text((50, 60), text)
        data = document.tobytes()
        document.close()
        return data

    def test_valid_pdf_and_docx(self):
        for content, extension in ((self.pdf(STRONG), ".pdf"),
                                   (docx_bytes(STRONG), ".docx")):
            text = self.read(content, extension)
            self.assertEqual(parser.find_name(text), "Asha Verman")
            self.assertEqual(parser.find_email(text), "asha@example.com")
            self.assertEqual(parser.find_phone(text), "+91 90000 00000")

    def test_scanned_or_damaged_files(self):
        for content, extension in ((self.pdf(""), ".pdf"),
                                   (b"%PDF broken", ".pdf"),
                                   (b"PK broken", ".docx")):
            with self.assertRaises(parser.ParseError):
                self.read(content, extension)

    def test_missing_facts_stay_empty(self):
        text = "SKILLS\nPython and other things I like to use"
        self.assertIsNone(parser.find_name(text))
        self.assertIsNone(parser.find_email(text))
        self.assertIsNone(parser.find_phone("2020 - 2024"))
        self.assertIsNone(parser.experience_years(text, {}))

    def test_experience(self):
        sections = {"experience": ["Jan 2020 - Jan 2022", "Jan 2021 - Jan 2023"]}
        self.assertEqual(parser.experience_years("", sections), 3.0)
        self.assertEqual(parser.experience_years(
            "4+ years of professional experience", {}), 4.0)
        self.assertEqual(parser.experience_years(
            "", {"experience": ["2024 - Present"]}, date(2026, 1, 1)), 2.0)

    def test_skill_aliases_and_false_matches(self):
        self.assertEqual(canonical("js"), "JavaScript")
        self.assertIsNotNone(find_skill("JavaScript", "Skills: JS, CSS"))
        self.assertIsNone(find_skill("Java", "JavaScript developer"))
        self.assertIsNone(find_skill("JavaScript", "Node.js server"))
        self.assertIsNone(find_skill("C", "Grade C. R&D team. C++ and C#"))
        self.assertIsNotNone(find_skill("C", "Languages: C, Java"))
        self.assertIsNone(find_skill("Go", "Go to college"))
        self.assertIsNone(find_skill("REST API", "the rest of the team"))
        self.assertIn("Python", extract_skills("Python."))

    def test_personal_details_removed(self):
        text = parser.scoring_text(
            STRONG + "Gender: Female\nPERSONAL DETAILS\nReligion x\n", "Asha Verman")
        for secret in ("Asha", "@", "90000", "Female", "Religion"):
            self.assertNotIn(secret, text)
        self.assertIn("Jan 2023 - Jan 2025", text)


if __name__ == "__main__":
    unittest.main()
