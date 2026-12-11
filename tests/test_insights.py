import io
import unittest

from common import STRONG, WEAK, AppTest, docx_bytes

from insights import agreement


class AgreementTests(unittest.TestCase):
    def test_same_opposite_and_too_few(self):
        self.assertEqual(agreement([1, 2, 3], [90, 50, 10]), 1.0)
        self.assertEqual(agreement([3, 2, 1], [90, 50, 10]), -1.0)
        self.assertIsNone(agreement([1, 2], [90, 50]))
        self.assertIsNone(agreement([1, 2, 3], [50, 50, 50]))


class PageTests(AppTest):
    def setUp(self):
        super().setUp()
        self.add_job()
        for number, text in enumerate([STRONG, WEAK, STRONG + "Extra line"]):
            self.upload(f"{number}.docx", docx_bytes(text))

    def test_why_and_verdict(self):
        self.assertIn(b"Why this score", self.client.get("/candidates/1").data)
        page = self.client.get("/jobs/1/compare?c=1&c=2").data
        self.assertIn(b"Who fits better", page)

    def test_accuracy_needs_each_number_once(self):
        self.post("/jobs/1/accuracy", judge="Ravi", p1="1", p2="1", p3="2")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM human_ranks"), [(0,)])
        self.post("/jobs/1/accuracy", judge="Ravi", p1="1", p2="3", p3="2")
        self.assertEqual(self.rows("SELECT COUNT(*) FROM human_ranks"), [(3,)])
        self.assertIn(b"Average agreement", self.client.get("/jobs/1/accuracy").data)


if __name__ == "__main__":
    unittest.main()
