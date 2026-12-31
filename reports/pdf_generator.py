"""Create the ranking report as a PDF."""
import io
from datetime import datetime
from xml.sax.saxutils import escape

from config import SITE_NAME
from ai_engine.achievements import label
from ai_engine.ranking_engine import GROUPS
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

DISCLAIMER = (
    "These scores show how closely resume text matches this job description. "
    "They are not predictions of job performance or hiring recommendations. "
    "Missing evidence does not prove a missing skill. Fairness across "
    "demographic groups has not been evaluated. A person must make every "
    "hiring decision.")


def ranking_report(job, rows, fairness):
    styles = getSampleStyleSheet()
    small = styles["BodyText"]

    def p(text, style=small):
        return Paragraph(escape(str(text)), style)

    story = [
        p(f"{SITE_NAME} ranking report: {job['title']}", styles["Title"]),
        p(f"Created {datetime.now():%d %b %Y, %H:%M} - {len(rows)} candidates"),
        Spacer(1, 8), p(DISCLAIMER), Spacer(1, 10),
    ]
    data = [["Rank", "Candidate", "Group", "Overall", "Skill", "Meaning", "Review"]]
    data += [[r["rank"], p(r["name"]), p(GROUPS[r["group"]]), f"{r['overall_score']:g}",
              f"{r['skill_score']:g}", f"{r['semantic_score']:g}",
              p(r["review_status"])] for r in rows]
    table = Table(data, colWidths=[34, 132, 88, 48, 38, 52, 100], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f4c43")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b8c0d8")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story += [table, Spacer(1, 12), p("Evidence for the top candidates",
                                      styles["Heading2"])]
    for r in rows[:10]:
        d = r["details"]
        found = ", ".join(f["skill"] for f in d["required_found"]) or "none"
        missing = ", ".join(d["required_missing"]) or "none"
        years = "not found" if d["years"] is None else f"{d['years']:g} years"
        story += [p(f"{r['rank']}. {r['name']}", styles["Heading3"]),
                  p(f"Required skills with evidence: {found}"),
                  p(f"Required skills without evidence: {missing}"),
                  p("Achievements: " + (", ".join(
                      label(k) for k in d["achievements"]) or "none found")),
                  p(f"Experience: {years}. Method: {d['method']}.")]
    story += [Spacer(1, 12), p("Fairness notes", styles["Heading2"]),
              p("Not used for scoring: " + "; ".join(fairness["excluded"]) + ".")]
    story += [p(x) for x in fairness["warnings"] + fairness["notes"]]
    story.append(p("Demographic fairness: not evaluable (no lawful audit data)."))
    buffer = io.BytesIO()
    SimpleDocTemplate(buffer, pagesize=A4, title=f"{SITE_NAME} ranking report",
                      leftMargin=42, rightMargin=42).build(story)
    return buffer.getvalue()
