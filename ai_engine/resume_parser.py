"""Read PDF/DOCX resumes and pick out facts.  Nothing is ever invented:
a value that cannot be found is left empty."""
import re
import zipfile
from datetime import date

import docx
import pymupdf
from docx.table import Table
from docx.text.paragraph import Paragraph

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_PAGES = 30
MAX_TEXT = 100_000


class ParseError(Exception):
    """A resume could not be read.  The message is shown to the user."""


def _read_pdf(path):
    try:
        with pymupdf.open(path) as document:
            if document.needs_pass:
                raise ParseError("The PDF is password protected.")
            if document.page_count > MAX_PAGES:
                raise ParseError(f"The PDF has more than {MAX_PAGES} pages.")
            return "\n".join(_page_text(page) for page in document)
    except ParseError:
        raise
    except Exception as error:
        raise ParseError("The PDF is damaged or not a real PDF.") from error


def _columns(page):
    """Find a two-column page.  Returns (x of the gap, y where the columns
    begin) or None.  Both sides must have a known section heading, so dates
    at the right edge or a table are not mistaken for a column."""
    lines = [(line["bbox"], "".join(s["text"] for s in line["spans"]))
             for block in page.get_text("dict")["blocks"] if block["type"] == 0
             for line in block["lines"]]
    lines = [(box, text) for box, text in lines if text.strip()]
    heads = [box for box, text in lines if _title(text) in _HEADING]
    if len(heads) < 2:
        return None
    floor = page.rect.height * 0.9  # a footer may run across the page
    best, spots = None, []
    for x in range(int(min(b[0] for b in heads)) + 40, int(max(b[0] for b in heads)) + 1, 2):
        start = max((box[3] for box, _ in lines
                     if box[0] < x - 1 and box[2] > x + 1 and box[1] < floor), default=0)
        if not (any(b[0] < x and b[1] >= start - 2 for b in heads)
                and any(b[0] >= x and b[1] >= start - 2 for b in heads)):
            continue
        if best is None or start < best - 0.5:
            best, spots = start, []
        if start <= best + 0.5:
            spots.append(x)
    return (spots[len(spots) // 2], best) if spots else None


def _page_text(page):
    """The words of a page, one column after the other."""
    found = _columns(page)
    if found is None:
        return page.get_text("text", sort=True)
    x, y = found
    wide, high = page.rect.width, page.rect.height

    def read(*box):
        return page.get_text("text", sort=True, clip=pymupdf.Rect(*box))

    def largest(left, right):
        sizes = [s["size"] for b in page.get_text(
                     "dict", clip=pymupdf.Rect(left, y, right, high))["blocks"]
                 if b["type"] == 0 for line in b["lines"] for s in line["spans"]
                 if s["text"].strip()]
        return max(sizes, default=0)

    top = read(0, 0, wide, y) if y else ""
    sides = [(0, x), (x, wide)]
    if not top.strip() and largest(*sides[1]) > largest(*sides[0]) + 1:
        sides.reverse()  # the name is on the right, so read that side first
    return "\n".join([top] + [read(a, y, b, high) for a, b in sides])


def _title(line):
    return " ".join(line.split()).strip(":-–— ").lower()


def _docx_lines(container, parent):
    """Paragraphs and table cells in the order they appear."""
    for child in container.iterchildren():
        if child.tag.endswith("}p"):
            yield Paragraph(child, parent).text
        elif child.tag.endswith("}tbl"):
            for row in Table(child, parent).rows:
                seen, cells = [], []
                for cell in row.cells:
                    if cell._tc not in seen:
                        seen.append(cell._tc)
                        cells.append(list(_docx_lines(cell._tc, cell)))
                # Columns made with a table: read the side with the name first.
                if (len(cells) == 2 and min(map(len, cells)) > 3
                        and find_name("\n".join(cells[1]))
                        and not find_name("\n".join(cells[0]))):
                    cells.reverse()
                for lines in cells:
                    yield from lines


def _read_docx(path):
    try:
        with zipfile.ZipFile(path) as archive:
            if sum(i.file_size for i in archive.infolist()) > 50 * 1024 * 1024:
                raise ParseError("The DOCX file is too large when unpacked.")
        document = docx.Document(path)
        lines = []
        for section in document.sections:
            lines += [p.text for p in section.header.paragraphs]
        lines += _docx_lines(document.element.body, document._body)
        return "\n".join(lines)
    except ParseError:
        raise
    except Exception as error:
        raise ParseError("The DOCX is damaged or not a real DOCX.") from error


def extract_text(path, extension):
    text = _read_pdf(path) if extension == ".pdf" else _read_docx(path)
    text = text.replace("\x00", "").replace("\xa0", " ")
    text = "\n".join(" ".join(line.split()) for line in text.splitlines())
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(re.findall(r"[^\W\d_]", text)) < 40:
        raise ParseError("No readable text. It may be empty or a scanned "
                         "image (OCR is not included).")
    return text[:MAX_TEXT]


# ---- Contact details ----
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?<![\w/])\+?\d[\d ()-]{8,16}\d(?!\w)")
URL = re.compile(r"(?:https?://|www\.|linkedin\.com|github\.com)\S+", re.I)
NOT_NAME = {"resume", "curriculum", "vitae", "cv", "profile", "summary",
            "objective", "developer", "engineer", "student", "contact",
            "education", "skills", "experience", "projects", "intern",
            "analyst", "designer", "manager", "career", "personal", "details",
            "sample"}


def find_email(text):
    match = EMAIL.search(text)
    return match.group(0) if match else None


def find_phone(text):
    for match in PHONE.finditer(text):
        value = match.group(0).strip()
        if re.fullmatch(r"(19|20)\d\d\s*-\s*(19|20)\d\d", value):
            continue
        if 10 <= len(re.sub(r"\D", "", value)) <= 13:
            return value
    return None


def find_name(text):
    """Only accept a clear 'Firstname Lastname' line near the top."""
    for line in [x.strip() for x in text.splitlines() if x.strip()][:4]:
        line = re.sub(r"^name\s*:\s*", "", line, flags=re.I)
        words = line.split()
        if (2 <= len(words) <= 4 and len(line) <= 40
                and all(re.fullmatch(r"[^\W\d_][^\W\d_'.-]*\.?|[A-Z]\.?", w)
                        for w in words)
                and all(w[0].isupper() for w in words)
                and not {w.lower().strip(".") for w in words} & NOT_NAME):
            return line.title() if line.isupper() else line
    return None


# ---- Sections ----
HEADINGS = {
    "skills": ["skills", "technical skills", "key skills", "core skills",
               "skill set", "technologies", "skills and tools"],
    "education": ["education", "academic background", "academics",
                  "educational qualification", "educational qualifications",
                  "qualifications"],
    "experience": ["experience", "work experience", "professional experience",
                   "employment history", "work history", "internship",
                   "internships", "internship / experience",
                   "internship/experience"],
    "projects": ["projects", "academic projects", "personal projects",
                 "key projects"],
    "certifications": ["certifications", "certification", "certificates",
                       "courses", "licenses and certifications"],
    "achievements": ["achievements", "awards", "awards and achievements",
                     "accomplishments", "honors", "honours",
                     "positions of responsibility", "extracurricular activities",
                     "achievements & activities", "achievements and activities",
                     "awards & achievements"],
    "personal": ["personal details", "personal information",
                 "personal profile"],
    "other": ["summary", "professional summary", "profile summary",
              "about me", "about", "reference", "additional details", "objective", "career objective", "profile",
              "languages", "languages known", "hobbies",
              "interests", "declaration", "references", "contact",
              "activities"],
}
_HEADING = {title: key for key, titles in HEADINGS.items() for title in titles}


def split_sections(text):
    sections, current = {}, "header"
    for line in text.splitlines():
        title = _title(line)
        if title in _HEADING:
            current = _HEADING[title]
            continue
        if line.strip():
            sections.setdefault(current, []).append(line.strip())
    return sections


# ---- Experience ----
MONTHS = {m: i for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
_MONTH = r"(?:(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*)?"
RANGE = re.compile(
    _MONTH + r"(?<!\d)((?:19|20)\d\d)\s*(?:-|–|—|to)\s*"
    r"(?:" + _MONTH + r"((?:19|20)\d\d)|(present|current|now|till date))", re.I)
STATED = re.compile(
    r"(\d{1,2}(?:\.\d)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?"
    r"(?:[a-z-]+\s+){0,3}experience", re.I)


def experience_years(text, sections, today=None):
    """Years stated in the resume, else added up from dates in the
    Experience section.  None means it could not be worked out."""
    today = today or date.today()
    stated = [float(m) for m in STATED.findall(text) if float(m) <= 50]
    if stated:
        return max(stated)
    spans = []
    for m1, y1, m2, y2, present in RANGE.findall(
            "\n".join(sections.get("experience", []))):
        start = int(y1) * 12 + MONTHS.get(m1.lower(), 1) - 1
        if present:
            end = today.year * 12 + today.month - 1
        else:
            end = int(y2) * 12 + MONTHS.get(m2.lower(), 1) - 1
        end = min(end, today.year * 12 + today.month - 1)
        if start <= end:
            spans.append((start, end))
    if not spans:
        return None
    spans.sort()
    total, (low, high) = 0, spans[0]
    for start, end in spans[1:]:
        if start <= high:
            high = max(high, end)
        else:
            total, low, high = total + high - low, start, end
    return round((total + high - low) / 12, 1)


# ---- Education ----
LEVELS = [
    (4, "Doctorate", r"(?i:ph\.?\s?d|doctorate)"),
    (3, "Master's", r"(?i:master'?s?|m\.\s?tech|mtech|m\.\s?pharm|m\.\s?sc|msc|mca|mba)|M\.\s?E\b|M\.\s?S\b"),
    (2, "Bachelor's", r"(?i:bachelor'?s?|b\.\s?tech|btech|b\.\s?pharm|mbbs|bds|b\.\s?ed|b\.\s?sc|bsc|bca|bba|b\.\s?com|undergraduate degree)|B\.\s?E\b|\bBE\b"),
    (1, "Diploma", r"(?i:diploma|polytechnic)"),
]


def education_level(text):
    """(level number, label) of the highest qualification named, or (0, None)."""
    for level, label, pattern in LEVELS:
        if re.search(r"(?<![A-Za-z])(?:" + pattern + r")(?![A-Za-z])", text):
            return level, label
    return 0, None


# ---- Privacy: text that is allowed to influence the score ----
PERSONAL_LINE = re.compile(
    r"^\W*(date of birth|d\.?o\.?b|age|gender|sex|marital status|nationality|"
    r"religion|caste|community|category|father'?s?\s*name|mother'?s?\s*name|"
    r"address|permanent address|blood group|disability|photo)\b\s*[:\-–]", re.I)


def scoring_text(text, name):
    """Remove contact and personal details before any matching is done."""
    lines, skipping = [], False
    for line in text.splitlines():
        title = _title(line)
        if title in _HEADING:
            skipping = _HEADING[title] == "personal"
        if skipping or PERSONAL_LINE.match(line):
            continue
        line = URL.sub(" ", EMAIL.sub(" ", line))
        line = PHONE.sub(
            lambda m: m.group(0) if RANGE.fullmatch(m.group(0).strip()) else " ",
            line)
        if name:
            line = re.sub(re.escape(name), " ", line, flags=re.I)
        if re.search(r"\w", line):
            lines.append(" ".join(line.split()).strip("| "))
    return "\n".join(lines)
