"""Check what was typed into a job form."""
import math

from ai_engine.achievements import clean_keys
from text_utils import split_skills

JOB_FIELDS = ("title", "description", "required_skills", "preferred_skills",
              "min_experience", "education", "wanted_achievements", "salary")


def validate_job(form):
    """Return (clean_data, list_of_errors)."""
    data = {name: form.get(name, "").strip() for name in JOB_FIELDS}
    errors = []
    data["wanted_achievements"] = ",".join(
        clean_keys(form.getlist("wanted_achievements")))

    if not data["title"]:
        errors.append("Job title is required.")
    elif len(data["title"]) > 120:
        errors.append("Job title must be 120 characters or fewer.")

    if len(data["description"]) < 30:
        errors.append("Job description must be at least 30 characters.")
    elif len(data["description"]) > 20000:
        errors.append("Job description must be 20,000 characters or fewer.")

    if len(data["salary"]) > 60:
        errors.append("Salary must be 60 characters or fewer.")

    required = split_skills(data["required_skills"])
    preferred = split_skills(data["preferred_skills"])
    if not required:
        errors.append("Enter at least one required skill.")
    overlap = {s.lower() for s in required} & {s.lower() for s in preferred}
    if overlap:
        errors.append("These skills are listed as both required and preferred: "
                      + ", ".join(sorted(overlap)))

    try:
        years = float(data["min_experience"] or 0)
        if not math.isfinite(years) or not 0 <= years <= 50:
            raise ValueError
    except ValueError:
        errors.append("Minimum experience must be a number from 0 to 50.")
        years = data["min_experience"]

    data["required_skills"] = ", ".join(required)
    data["preferred_skills"] = ", ".join(preferred)
    data["min_experience"] = years
    return data, errors
