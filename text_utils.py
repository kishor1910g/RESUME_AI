"""Small text helpers shared by several files."""
import re


def split_skills(text):
    """Turn 'Python, SQL' (commas or new lines) into a clean list."""
    skills, seen = [], set()
    for part in re.split(r"[,;\n]", text or ""):
        skill = " ".join(part.split())
        if skill and skill.lower() not in seen:
            seen.add(skill.lower())
            skills.append(skill)
    return skills
