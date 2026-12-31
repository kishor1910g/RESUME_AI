"""Build a neat resume (PDF or Word) from a form, in a chosen design.

No age, gender, religion or similar fields exist on purpose: the ranking
never uses them.  A photo is optional and has no effect on the ranking,
which reads only the words of a resume."""
import re

import resume_pdf
import resume_photo
import resume_word

ROWS = 3  # education, experience and project entries on the form
EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
LIMITS = {"name": 80, "email": 120, "phone": 30, "city": 60, "summary": 500,
          "skills": 400, "achievements": 800, "certifications": 800,
          "line": 150, "details": 500, "headline": 80, "links": 200,
          "languages": 150, "interests": 200, "references": 500}

# key: (name shown, short description), in the order they are offered
DESIGNS = {
    "classic": ("Classic", "One column, black and white"),
    "navy": ("Navy panel", "Dark side panel, round photo"),
    "green": ("Green panel", "Light panel, education table"),
    "teal": ("Teal bars", "Two columns with soft bars"),
    "border": ("Border", "Thin frame, dates on the left"),
    "mono": ("Timeline", "Two columns with a timeline"),
}

# Made-up details for showing the builder without typing everything.
DEMO = {
    "name": "Kishore G", "email": "kishore.demo@example.com",
    "phone": "+91 90000 00000", "city": "Chennai",
    "headline": "Robotics and AI Student", "links": "linkedin.com/in/example, github.com/example",
    "summary": "Robotics and AI student who enjoys building practical software "
               "and automation projects. Looking for an entry-level engineering role.",
    "skills": "Python, SQL, Git, HTML, CSS, JavaScript, Flask, Machine Learning, Communication",
    "education": [{"degree": "B.Tech Robotics and AI",
                   "school": "Example Institute of Technology", "year": "2022 - 2026",
                   "score": "CGPA 8.2"}],
    "experience": [{"role": "Software Intern", "org": "Example Works",
                    "period": "Jan 2025 - Jun 2025",
                    "details": "Built a small Flask tool that saved the team manual work\n"
                               "Wrote SQL reports and fixed bugs found in testing"}],
    "projects": [{"title": "Resume screening web app",
                  "details": "Ranks resumes against a job using skills and meaning match\n"
                             "Built with Python, Flask and SQLite"},
                 {"title": "Chat app",
                  "details": "Simple chat built in Python with a web page"}],
    "achievements": "Won first place in a college hackathon\nLed the robotics club project team",
    "certifications": "Python for Everybody, Coursera\nSQL Basics, Example Academy",
    "languages": "Tamil, English", "interests": "Robotics, Chess",
}
_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def clean(text):
    return " ".join(_CONTROL.sub(" ", text or "").split())


def lines(text):
    """One non-empty cleaned item per line of a text box."""
    return [clean(line) for line in (text or "").splitlines() if clean(line)]


def read_form(form, photo=None, saved_photo=""):
    """Return (data, errors) from the submitted form.  photo is a newly
    chosen file; saved_photo is the one kept from last time."""
    errors = []
    data = {key: clean(form.get(key, "")) for key in
            ("name", "headline", "email", "phone", "city", "links", "summary",
             "skills", "languages", "interests")}
    for key in ("achievements", "certifications", "references"):
        data[key] = "\n".join(lines(form.get(key, "")))
    for group, fields in (("education", ("degree", "school", "year", "score")),
                          ("experience", ("role", "org", "period", "details")),
                          ("projects", ("title", "details"))):
        data[group] = []
        for n in range(ROWS):
            row = {f: clean(form.get(f"{group}_{f}_{n}", "")) if f != "details"
                   else "\n".join(lines(form.get(f"{group}_{f}_{n}", "")))
                   for f in fields}
            if any(row.values()):
                data[group].append(row)
    design = form.get("design", "")
    data["design"] = design if design in DESIGNS else "classic"
    data["declaration"] = bool(form.get("declaration"))
    data["photo"] = saved_photo if form.get("keep_photo") else ""
    if photo is not None and photo.filename:
        fresh, problem = resume_photo.read(photo)
        data["photo"] = fresh or data["photo"]
        if problem:
            errors.append(problem)
    for key, limit in LIMITS.items():
        if key in data and len(data[key]) > limit:
            errors.append(f"{key.capitalize()} is too long (at most {limit} characters).")
    for group in ("education", "experience", "projects"):
        for row in data[group]:
            for key, value in row.items():
                if len(value) > (LIMITS["details"] if key == "details" else LIMITS["line"]):
                    errors.append("One of the entries is too long. Shorten it.")
                    break
    if not data["name"]:
        errors.append("Enter your full name.")
    if not EMAIL.match(data["email"]):
        errors.append("Enter a valid email address.")
    if not data["education"]:
        errors.append("Add at least one education entry.")
    if not data["skills"]:
        errors.append("List your skills, separated by commas.")
    return data, list(dict.fromkeys(errors))


def words(text):
    return [w for w in (part.strip() for part in text.split(",")) if w]


def parts(data):
    """The filled-in sections: {key: {title, kind, key, items or entries}}."""
    out = {}

    def add(key, title, kind, items):
        if items:
            name = "entries" if kind == "entries" else "items"
            out[key] = {"key": key, "title": title, "kind": kind, name: items}

    def entry(title, below="", date="", extra="", details=""):
        if not title:
            title, below = below, ""
        return {"title": title or "Project", "below": below, "date": date,
                "extra": extra, "points": details.splitlines()}

    add("contact", "CONTACT", "contact",
        [(k, data[k]) for k in ("phone", "email", "city") if data[k]]
        + [("links", link) for link in words(data["links"])])
    add("summary", "SUMMARY", "text", [data["summary"]] if data["summary"] else [])
    add("skills", "SKILLS", "words", words(data["skills"]))
    add("education", "EDUCATION", "entries", [
        entry(e["degree"], e["school"], e["year"], e.get("score", ""))
        for e in data["education"]])
    add("experience", "EXPERIENCE", "entries", [
        entry(e["role"], e["org"], e["period"], details=e["details"])
        for e in data["experience"]])
    add("projects", "PROJECTS", "entries", [
        entry(p["title"], details=p["details"]) for p in data["projects"]])
    for key in ("achievements", "certifications", "references"):
        add(key, key.upper(), "list", data[key].splitlines())
    add("languages", "LANGUAGES", "words", words(data["languages"]))
    add("interests", "INTERESTS", "words", words(data["interests"]))
    if data["declaration"]:
        add("declaration", "DECLARATION", "text",
            ["I declare that the information above is true to the best of my knowledge."])
    return out


def complete(data):
    """Fill in anything a draft from an earlier version does not have."""
    empty = dict.fromkeys(("name", "headline", "email", "phone", "city", "links",
                           "summary", "skills", "languages", "interests", "achievements",
                           "certifications", "references", "photo"), "")
    empty.update(education=[], experience=[], projects=[], declaration=False,
                 design="classic")
    return {**empty, **data}


def make_pdf(data, subject=""):
    data = complete(data)
    return resume_pdf.make(data, parts(data), data["design"], subject)


def make_docx(data):
    data = complete(data)
    return resume_word.make(data, parts(data), data["design"])
