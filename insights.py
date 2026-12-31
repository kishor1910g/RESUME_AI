"""Explain a score, compare candidates and check ranking against people."""
import config
from ai_engine.achievements import label
from text_utils import split_skills


def breakdown(job, item):
    """Where each point of the overall score came from, and what was missed."""
    d = item["details"]
    wanted = d.get("wanted_achievements") or []
    keep = 1 - config.ACHIEVEMENT_WEIGHT if wanted else 1
    skill_points = 100 * config.SKILL_WEIGHT * keep
    required = split_skills(job["required_skills"])
    preferred = split_skills(job["preferred_skills"])
    parts = []

    def add(group, label, earned, possible):
        parts.append({"group": group, "label": label,
                      "earned": round(earned, 1), "possible": round(possible, 1)})

    for names, found_key, share, group in (
            (required, "required_found", 0.8 if preferred else 1.0, "Required skill"),
            (preferred, "preferred_found", 0.2, "Preferred skill")):
        found = {f["skill"] for f in d[found_key]}
        for name in names:
            each = skill_points * share / len(names)
            add(group, name, each if name in found else 0, each)
    meaning = 100 * config.SEMANTIC_WEIGHT * keep
    add("Meaning", "Resume is close to the job description",
        meaning * item["semantic_score"] / 100, meaning)
    for kind in wanted:
        each = 100 * config.ACHIEVEMENT_WEIGHT / len(wanted)
        add("Achievement", kind, each if kind in d["achievements"] else 0, each)
    return parts


def rank_reasons(job, rows):
    """Add a plain sentence to each ranked person: why this place."""
    for position, row in enumerate(rows):
        totals = {}
        for part in breakdown(job, row):
            name = {"Required skill": "skills", "Preferred skill": "skills",
                    "Meaning": "meaning"}.get(part["group"], "achievements")
            earned, possible = totals.get(name, (0, 0))
            totals[name] = (earned + part["earned"], possible + part["possible"])
        text = "Points: " + ", ".join(
            f"{name} {earned:.0f} of {possible:.0f}"
            for name, (earned, possible) in totals.items()) + "."
        following = rows[position + 1] if position + 1 < len(rows) else None
        if following and following["source"] == row["source"]:
            gap = round(row["overall_score"] - following["overall_score"], 1)
            text += (f" {gap:g} points ahead of #{following['rank']}." if gap
                     else f" Same score as #{following['rank']}.")
        elif following:
            text += " The people after this are from the common pool."
        row["reason"] = text


def verdict(rows):
    """Plain words on who fits better, from the same evidence as the scores."""
    first, second = sorted(rows, key=lambda r: -r["overall_score"])[:2]
    gap = round(first["overall_score"] - second["overall_score"], 1)

    def found(row):
        d = row["details"]
        return [f["skill"] for f in d["required_found"] + d["preferred_found"]]

    only_first = [s for s in found(first) if s not in found(second)]
    only_second = [s for s in found(second) if s not in found(first)]
    if gap < 3:
        headline = (f"{first['name']} and {second['name']} are too close to "
                    f"call ({first['overall_score']}% and "
                    f"{second['overall_score']}%).")
    else:
        headline = (f"{first['name']} matches this job better than "
                    f"{second['name']}: {first['overall_score']}% against "
                    f"{second['overall_score']}%.")
    reasons = []
    if only_first:
        reasons.append(f"Only {first['name']} shows: {', '.join(only_first)}.")
    if only_second:
        reasons.append(f"Only {second['name']} shows: {', '.join(only_second)}.")
    if not only_first and not only_second:
        reasons.append("Both show the same job skills.")
    reasons.append(f"Meaning score: {first['semantic_score']} against "
                   f"{second['semantic_score']}.")
    reasons.append("Check this in an interview. A person makes the decision.")
    return {"headline": headline, "reasons": reasons}


def _average_ranks(values):
    """Rank 1 for the smallest value; equal values share the average rank."""
    ordered = sorted(values)
    return [ordered.index(v) + (ordered.count(v) + 1) / 2 for v in values]


def agreement(people, app_scores):
    """Spearman rank correlation of a person's order with the app's scores.

    people: positions given by a person (1 = best).  Returns None when it
    cannot be worked out (fewer than 3, or the app gave everyone one score).
    """
    if len(people) < 3:
        return None
    a = _average_ranks(people)
    b = _average_ranks([-score for score in app_scores])
    mean = (len(a) + 1) / 2
    top = sum((x - mean) * (y - mean) for x, y in zip(a, b))
    bottom = (sum((x - mean) ** 2 for x in a)
              * sum((y - mean) ** 2 for y in b)) ** 0.5
    return round(top / bottom, 2) if bottom else None


def resume_tips(job, item):
    """For an applicant: what would raise the match, biggest gain first.
    Only the resume text is judged, so each tip starts with "if"."""
    d = item["details"]
    tips = []
    for part in breakdown(job, item):
        gain = part["possible"] - part["earned"]
        if gain < 0.5:
            continue
        if part["group"] in ("Required skill", "Preferred skill"):
            must = "asked for" if part["group"][0] == "R" else "good to have"
            tips.append((gain, f"{part['label']} is {must}, but not found in "
                         "your resume. If you know it, name it in your Skills "
                         "section and in a project where you used it."))
        elif part["group"] == "Achievement":
            tips.append((gain, f"The company looks for: {label(part['label'])}. "
                         "If you have one, add a line about it."))
        elif item["semantic_score"] < 50:
            tips.append((gain, "Describe your projects and work in more detail, "
                         "close to what this job does. Say what you built and "
                         "which tools you used."))
    tips.sort(key=lambda tip: -tip[0])
    if d["experience_ok"] is False:
        tips.append((0, f"The job asks for {float(job['min_experience']):g} "
                     "years of experience. If you have more than your resume "
                     "shows, add the start and end months."))
    return tips[:8]
