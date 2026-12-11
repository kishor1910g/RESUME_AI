"""Turn the evidence into scores.  Only job requirements are used."""
import config
from ai_engine import resume_parser as parser
from ai_engine.achievements import clean_keys, find_achievements
from ai_engine.skill_extractor import extract_skills, find_skill

REQUIRED_SHARE = 0.80  # of the skill score, when preferred skills exist


def match_skills(wanted, text):
    found, missing = [], []
    for skill in wanted:
        line = find_skill(skill, text)
        if line:
            found.append({"skill": skill, "evidence": line})
        else:
            missing.append(skill)
    return found, missing


def skill_score(required_found, required_total, preferred_found, preferred_total):
    required = required_found / required_total if required_total else 0
    if not preferred_total:
        return round(required * 100, 1)
    preferred = preferred_found / preferred_total
    return round((required * REQUIRED_SHARE
                  + preferred * (1 - REQUIRED_SHARE)) * 100, 1)


GROUPS = {"strong": "Strong match", "possible": "Possible match",
          "low": "Low match"}


def group_for(overall, skills):
    """Sort a candidate into a review group.  Nobody is rejected by this."""
    if skills >= 75 and overall >= 60:
        return "strong"
    if skills >= 50:
        return "possible"
    return "low"


def evaluate(job, required, preferred, resume_text, name, matcher):
    """Score one resume for one job and keep the reasons."""
    text = parser.scoring_text(resume_text, name)
    sections = parser.split_sections(text)
    found_req, miss_req = match_skills(required, text)
    found_pref, miss_pref = match_skills(preferred, text)
    skills = skill_score(len(found_req), len(required),
                         len(found_pref), len(preferred))
    job_text = f"{job['title']}. {job['description']}"
    semantic, method, passage = matcher.score(job_text, text)
    base = skills * config.SKILL_WEIGHT + semantic * config.SEMANTIC_WEIGHT

    achievements = find_achievements(text, sections)
    wanted = clean_keys((job["wanted_achievements"] or "").split(","))
    achievement_score = None
    if wanted:
        achievement_score = round(
            100 * sum(k in achievements for k in wanted) / len(wanted), 1)
        base = (base * (1 - config.ACHIEVEMENT_WEIGHT)
                + achievement_score * config.ACHIEVEMENT_WEIGHT)
    overall = round(base, 1)

    years = parser.experience_years(text, sections)
    needed = float(job["min_experience"] or 0)
    experience_ok = None if years is None else years >= needed
    if needed == 0:
        experience_ok = True

    level, label = parser.education_level(
        "\n".join(sections.get("education", [])) or text)
    wanted_level = parser.education_level(job["education"] or "")[0]
    education_ok = (level >= wanted_level) if level and wanted_level else None

    details = {
        "required_found": found_req, "required_missing": miss_req,
        "preferred_found": found_pref, "preferred_missing": miss_pref,
        "all_skills": extract_skills(text),
        "years": years, "experience_ok": experience_ok,
        "education_label": label, "education_ok": education_ok,
        "education": sections.get("education", [])[:8],
        "experience": sections.get("experience", [])[:14],
        "projects": sections.get("projects", [])[:14],
        "certifications": sections.get("certifications", [])[:8],
        "achievements": achievements, "wanted_achievements": wanted,
        "achievement_score": achievement_score,
        "method": method, "passage": passage,
    }
    return skills, semantic, overall, details
