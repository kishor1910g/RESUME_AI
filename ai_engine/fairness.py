"""Fairness review.  It reports what was done; it cannot prove fairness."""
import re

from ai_engine.semantic_matcher import BACKUP

EXCLUDED = ["Name", "Email, phone and web links", "Date of birth and age",
            "Gender and marital status", "Religion, caste and nationality",
            "Parents' names and address", "Disability and blood group",
            "Photographs (never read)"]

# Wording in a job advert that may discourage some groups.
RISKY = {
    r"\byoung\b|\bage\s*(limit|below|under)\b": "refers to age",
    r"\b(male|female)\b(?!\s*connector)": "refers to gender",
    r"\b(he|his|she|her)\b": "uses a gendered pronoun",
    r"\bnative\s+speaker\b": "may exclude fluent non-native speakers",
    r"\b(unmarried|married|bachelor only)\b": "refers to marital status",
    r"\bphysically fit\b": "may exclude people with disabilities",
    r"\b(rockstar|ninja|aggressive)\b": "is informal or loaded wording",
}


def review(job, rows):
    """rows: dicts with a 'details' entry, one per scored resume."""
    text = " ".join([job["title"], job["description"], job["education"] or ""])
    warnings = []
    for pattern, reason in RISKY.items():
        match = re.search(pattern, text, re.I)
        if match:
            warnings.append(f'"{match.group(0)}" {reason}.')
    notes = []
    total = len(rows)
    if total:
        unknown = sum(r["details"]["years"] is None for r in rows)
        if unknown:
            notes.append(f"Experience could not be worked out for {unknown} of "
                         f"{total} resumes. Layout can cause this.")
        methods = {r["details"]["method"] for r in rows}
        if len(methods) > 1:
            notes.append("Scores were made with different methods. Use "
                         "'Re-score all' before comparing them.")
        if BACKUP in methods:
            notes.append("The backup word-overlap method was used, which "
                         "favours resumes that copy the job's wording.")
    return {"warnings": warnings, "notes": notes, "excluded": EXCLUDED}
