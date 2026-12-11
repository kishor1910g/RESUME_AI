"""Find the kinds of achievement a tech recruiter looks for."""
import re

# key: (label shown to the user, pattern)
KINDS = {
    "internship": ("Internship", r"\bintern(ship)?s?\b"),
    "certification": ("Certification", r"\b(certified|certification|certificate)s?\b"),
    "hackathon": ("Hackathon or contest",
                  r"\b(hackathons?|code-?athons?|competitions?|contests?|olympiad)\b"),
    "award": ("Award or scholarship",
              r"\b(award(ed|s)?|prizes?|winner|won|scholarships?|topper|medal|"
              r"(first|second|third|1st|2nd|3rd) (place|rank))\b"),
    "publication": ("Paper or patent",
                    r"\b(published|publications?|journal|patents?|conference paper)\b"),
    "opensource": ("Open source",
                   r"\b(open[- ]source|pull requests?|contributor)\b"),
    "impact": ("Measured results",
               r"\b(increased|improved|reduced|cut|saved|boosted|raised)\b.{0,60}?\d+\s*%"),
    "leadership": ("Leadership",
                   r"\b(team lead(er)?|led (a|the)|captain|president|secretary|"
                   r"coordinator|organi[sz]ed|mentored)\b"),
}


def label(key):
    return KINDS[key][0]


def clean_keys(keys):
    """Keep only known achievement keys, in a fixed order."""
    chosen = set(keys)
    return [key for key in KINDS if key in chosen]


def find_achievements(text, sections):
    """{key: the line that shows it}"""
    found = {}
    if sections.get("certifications"):
        found["certification"] = sections["certifications"][0][:200]
    for line in text.splitlines():
        for key, (_, pattern) in KINDS.items():
            if key not in found and re.search(pattern, line, re.I):
                found[key] = line.strip()[:200]
    return found
