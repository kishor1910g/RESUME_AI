"""Build a neat one-column resume (PDF or Word) from a form.

No photo, age, gender, religion or similar fields exist on purpose: the
ranking never uses them, so a resume does not need them."""
import io
import re
from xml.sax.saxutils import escape

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (HRFlowable, KeepTogether, ListFlowable, ListItem,
                                Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

ROWS = 3  # education, experience and project entries on the form
EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
LIMITS = {"name": 80, "email": 120, "phone": 30, "city": 60, "summary": 500,
          "skills": 400, "achievements": 800, "certifications": 800,
          "line": 150, "details": 500}
ACCENT = "1F4E3D"

# Made-up details for showing the builder without typing everything.
DEMO = {
    "name": "Kishore G", "email": "kishore.demo@example.com",
    "phone": "+91 90000 00000", "city": "Chennai",
    "summary": "Robotics and AI student who enjoys building practical software "
               "and automation projects. Looking for an entry-level engineering role.",
    "skills": "Python, SQL, Git, HTML, CSS, JavaScript, Flask, Machine Learning, Communication",
    "education": [{"degree": "B.Tech Robotics and AI",
                   "school": "Example Institute of Technology", "year": "2022 - 2026"}],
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
}
_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def clean(text):
    return " ".join(_CONTROL.sub(" ", text or "").split())


def lines(text):
    """One non-empty cleaned item per line of a text box."""
    return [clean(line) for line in (text or "").splitlines() if clean(line)]


def read_form(form):
    """Return (data, errors) from the submitted form."""
    errors = []
    data = {key: clean(form.get(key, "")) for key in
            ("name", "email", "phone", "city", "summary", "skills")}
    for key in ("achievements", "certifications"):
        data[key] = "\n".join(lines(form.get(key, "")))
    for group, fields in (("education", ("degree", "school", "year")),
                          ("experience", ("role", "org", "period", "details")),
                          ("projects", ("title", "details"))):
        data[group] = []
        for n in range(ROWS):
            row = {f: clean(form.get(f"{group}_{f}_{n}", "")) if f != "details"
                   else "\n".join(lines(form.get(f"{group}_{f}_{n}", "")))
                   for f in fields}
            if any(row.values()):
                data[group].append(row)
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


def sections(data):
    """The resume as (heading, items) blocks shared by PDF and DOCX.
    Item kinds: ('entry', left, right, below) a bold title with a date on the
    right and an italic line below, ('text', t), ('bullet', t), ('title', t)."""
    out = []
    if data["summary"]:
        out.append(("SUMMARY", [("text", data["summary"])]))
    out.append(("SKILLS", [("text", data["skills"])]))
    block = []
    for e in data["education"]:
        block.append(("entry", e["degree"] or e["school"], e["year"],
                      e["school"] if e["degree"] else ""))
    out.append(("EDUCATION", block))
    block = []
    for e in data["experience"]:
        block.append(("entry", e["role"] or e["org"], e["period"],
                      e["org"] if e["role"] else ""))
        block += [("bullet", t) for t in e["details"].splitlines()]
    if block:
        out.append(("EXPERIENCE", block))
    block = []
    for p in data["projects"]:
        block.append(("title", p["title"] or "Project"))
        block += [("bullet", t) for t in p["details"].splitlines()]
    if block:
        out.append(("PROJECTS", block))
    for key, title in (("achievements", "ACHIEVEMENTS"),
                       ("certifications", "CERTIFICATIONS")):
        if data[key]:
            out.append((title, [("bullet", t) for t in data[key].splitlines()]))
    return out


def contact(data):
    return "   |   ".join(p for p in (data["email"], data["phone"], data["city"]) if p)


def make_pdf(data):
    buffer = io.BytesIO()
    margin = 18 * mm
    document = SimpleDocTemplate(
        buffer, pagesize=A4, leftMargin=margin, rightMargin=margin,
        topMargin=14 * mm, bottomMargin=14 * mm, title=data["name"] + " - Resume",
        author=data["name"])
    width = A4[0] - 2 * margin
    ink = colors.HexColor("#" + ACCENT)
    grey = colors.HexColor("#555555")
    text = colors.HexColor("#222222")
    name = ParagraphStyle("n", fontName="Helvetica-Bold", fontSize=24, leading=28,
                          textColor=colors.white)
    meta = ParagraphStyle("m", fontName="Helvetica", fontSize=9.5, leading=13,
                          textColor=colors.HexColor("#D5E8DD"))
    head = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=10.5, leading=13,
                          textColor=ink, spaceBefore=11, spaceAfter=1)
    title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=10.5, leading=13.5,
                           textColor=text)
    right = ParagraphStyle("r", parent=title, fontName="Helvetica", fontSize=9.5,
                           textColor=grey, alignment=2)
    below = ParagraphStyle("b", fontName="Helvetica-Oblique", fontSize=10, leading=13,
                           textColor=grey)
    body = ParagraphStyle("s", fontName="Helvetica", fontSize=10, leading=14, textColor=text)
    # Header band: a full-width dark green block drawn behind the name.
    band_height = 34 * mm

    def draw_band(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(ink)
        canvas.rect(0, A4[1] - band_height, A4[0], band_height, stroke=0, fill=1)
        canvas.restoreState()

    story = [Spacer(1, 2 * mm), Paragraph(escape(data["name"]), name),
             Paragraph(escape(contact(data)), meta), Spacer(1, 12 * mm)]
    for heading, items in sections(data):
        group = [Paragraph(heading, head),
                 HRFlowable(width="100%", thickness=0.8, color=ink, spaceAfter=4)]
        bullets = []
        first = True
        for kind, *parts in items + [("end",)]:
            if kind != "bullet" and bullets:
                group.append(ListFlowable(bullets, bulletType="bullet", start="\u2022",
                                          leftIndent=13, bulletFontSize=9,
                                          bulletColor=ink))
                bullets = []
            if kind == "bullet":
                bullets.append(ListItem(Paragraph(escape(parts[0]), body)))
                continue
            if kind == "entry":
                row = Table([[Paragraph(escape(parts[0]), title),
                              Paragraph(escape(parts[1]), right)]],
                            colWidths=[(width - 12) * 0.72, (width - 12) * 0.28], hAlign="LEFT")
                row.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0),
                                         ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                         ("TOPPADDING", (0, 0), (-1, -1), 4 if not first else 0),
                                         ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                                         ("VALIGN", (0, 0), (-1, -1), "TOP")]))
                group.append(row)
                if parts[2]:
                    group.append(Paragraph(escape(parts[2]), below))
            elif kind == "title":
                group.append(Spacer(1, 0 if first else 4))
                group.append(Paragraph(escape(parts[0]), title))
            elif kind == "text":
                group.append(Paragraph(escape(parts[0]), body))
            first = False
        # keep a heading with its first lines so it never sits alone at a page end
        story.append(KeepTogether(group[:3]))
        story += group[3:]
    document.build(story, onFirstPage=draw_band)
    return buffer.getvalue()


def _rule(paragraph, color=ACCENT):
    """Thin line under a paragraph (Word has no plain 'rule' call)."""
    border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    for key, value in (("val", "single"), ("sz", "6"), ("space", "1"), ("color", color)):
        bottom.set(qn("w:" + key), value)
    border.append(bottom)
    paragraph._p.get_or_add_pPr().append(border)


def _shade(paragraph, color=ACCENT):
    shade = OxmlElement("w:shd")
    for key, value in (("val", "clear"), ("color", "auto"), ("fill", color)):
        shade.set(qn("w:" + key), value)
    paragraph._p.get_or_add_pPr().append(shade)


def make_docx(data):
    document = docx.Document()
    for section in document.sections:
        section.left_margin = section.right_margin = Pt(51)
        section.top_margin, section.bottom_margin = Pt(36), Pt(42)
    width = document.sections[0].page_width - document.sections[0].left_margin \
        - document.sections[0].right_margin
    normal = document.styles["Normal"]
    normal.font.name, normal.font.size = "Calibri", Pt(10.5)
    ink = RGBColor.from_string(ACCENT)
    grey = RGBColor(0x55, 0x55, 0x55)
    # Header band: shaded paragraphs with white name and light contact line.
    top = document.add_paragraph()
    run = top.add_run(data["name"])
    run.bold, run.font.size, run.font.color.rgb = True, Pt(24), RGBColor(255, 255, 255)
    top.paragraph_format.space_after = Pt(0)
    _shade(top)
    info = document.add_paragraph()
    run = info.add_run(contact(data))
    run.font.size, run.font.color.rgb = Pt(10), RGBColor(0xD5, 0xE8, 0xDD)
    info.paragraph_format.space_after = Pt(4)
    _shade(info)
    for heading, items in sections(data):
        p = document.add_paragraph()
        p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(10), Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(heading)
        r.bold, r.font.size, r.font.color.rgb = True, Pt(11), ink
        _rule(p)
        for kind, *parts in items:
            if kind == "bullet":
                q = document.add_paragraph(parts[0], style="List Bullet")
            elif kind == "entry":
                q = document.add_paragraph()
                q.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
                q.paragraph_format.space_before = Pt(3)
                q.paragraph_format.keep_with_next = bool(parts[2])
                r = q.add_run(parts[0])
                r.bold = True
                if parts[1]:
                    r = q.add_run("\t" + parts[1])
                    r.font.size, r.font.color.rgb = Pt(10), grey
                if parts[2]:
                    q.paragraph_format.space_after = Pt(0)
                    q = document.add_paragraph()
                    r = q.add_run(parts[2])
                    r.italic, r.font.color.rgb = True, grey
            elif kind == "title":
                q = document.add_paragraph()
                q.paragraph_format.space_before = Pt(3)
                q.paragraph_format.keep_with_next = True
                q.add_run(parts[0]).bold = True
            else:
                q = document.add_paragraph(parts[0])
            q.paragraph_format.space_after = Pt(1)
            q.alignment = WD_ALIGN_PARAGRAPH.LEFT
    buffer = io.BytesIO()
    document.core_properties.title = data["name"] + " - Resume"
    document.core_properties.author = data["name"]
    document.save(buffer)
    return buffer.getvalue()
