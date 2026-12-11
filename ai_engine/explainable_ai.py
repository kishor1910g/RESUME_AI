"""Plain-language reasons for a score."""
import config
from ai_engine.achievements import label


def explain(job, skill, semantic, overall, d):
    total = len(d["required_found"]) + len(d["required_missing"])
    formula = (f"{config.SKILL_WEIGHT:.0%} of skill score {skill:g} + "
               f"{config.SEMANTIC_WEIGHT:.0%} of meaning score {semantic:g}")
    wanted = d["wanted_achievements"]
    if wanted:
        formula = (f"{1 - config.ACHIEVEMENT_WEIGHT:.0%} of ({formula}) + "
                   f"{config.ACHIEVEMENT_WEIGHT:.0%} of achievement score "
                   f"{d['achievement_score']:g}")
    lines = [
        f"Overall {overall:g} = {formula}.",
        f"{len(d['required_found'])} of {total} required skills have evidence "
        "in the resume text.",
    ]
    preferred = len(d["preferred_found"]) + len(d["preferred_missing"])
    if preferred:
        lines.append(f"{len(d['preferred_found'])} of {preferred} preferred "
                     "skills have evidence.")
    if d["required_missing"]:
        lines.append("No evidence found for: "
                     + ", ".join(d["required_missing"])
                     + ". This does not prove the candidate lacks them.")
    if wanted:
        have = [label(k) for k in wanted if k in d["achievements"]]
        lines.append(f"Asked achievements found: {len(have)} of {len(wanted)}"
                     + (f" ({', '.join(have)})." if have else "."))
    needed = float(job["min_experience"] or 0)
    if needed:
        if d["years"] is None:
            lines.append("Years of experience could not be worked out; "
                         "check the resume.")
        else:
            word = "meets" if d["experience_ok"] else "is below"
            lines.append(f"About {d['years']:g} years found, which {word} the "
                         f"minimum of {needed:g}.")
    if job["education"]:
        answer = {True: "appears to meet", False: "appears to be below",
                  None: "could not be compared with"}[d["education_ok"]]
        lines.append(f"Education {answer} the requirement.")
    lines.append("Experience and education are shown for review and do not "
                 "change the score.")
    return lines
