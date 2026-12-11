"""Explain a score, compare candidates and check ranking against people."""
import config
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
