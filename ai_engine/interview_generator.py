"""Interview questions built from templates and the resume's own evidence."""

CHECK = ("Education", "Certifications")


def questions(job, d):
    """Return a list of (group, question)."""
    result = []
    for item in d["required_found"][:4]:
        result.append(("Verify a skill",
                       f"Describe a task where you used {item['skill']}. What "
                       "did you build, and what was difficult?"))
    for skill in d["required_missing"][:3]:
        result.append(("Explore a gap",
                       f"The role needs {skill}. What experience do you have "
                       "with it, or how would you learn it?"))
    projects = [p for p in d["projects"] if 8 < len(p) < 90]
    for line in projects[:2]:
        title = line.lstrip("•-*▪● ").split(":")[0].split(" - ")[0].strip()
        result.append(("Projects",
                       f"Your resume mentions '{title}'. What was your own part "
                       "in it, and what would you change now?"))
    if d["years"]:
        result.append(("Experience",
                       "Which responsibility from your experience is closest "
                       f"to this {job['title']} role, and why?"))
    result.append(("Role",
                   "Tell us how you would approach your first two weeks as "
                   f"{job['title']}."))
    return result
