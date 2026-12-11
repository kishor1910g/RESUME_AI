import unittest

import companies
from ai_engine.skill_extractor import LIST_ONLY, canonical, SKILLS
from job_presets import PRESETS


class IndustryTests(unittest.TestCase):
    def test_every_role_uses_known_skills(self):
        known = {name.lstrip("=") for name in SKILLS} | LIST_ONLY
        for key, job in PRESETS.items():
            for field in ("required_skills", "preferred_skills"):
                for skill in job[field].split(","):
                    skill = skill.strip()
                    self.assertIn(canonical(skill), known, (key, skill))

    def test_new_companies_use_real_roles(self):
        names = [row[0] for row in companies.MORE_COMPANIES]
        self.assertEqual(len(names), len(set(names)))
        for _, _, _, roles in companies.MORE_COMPANIES:
            for role in roles:
                self.assertIn(role, PRESETS)
        industries = {row[1] for row in companies.MORE_COMPANIES}
        self.assertGreaterEqual(len(industries), 12)


if __name__ == "__main__":
    unittest.main()
