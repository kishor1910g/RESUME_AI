"""Write a resume as a Word file in the same six designs as the PDF."""
import io

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Emu, Pt, RGBColor

import resume_photo

CENTRE = WD_ALIGN_PARAGRAPH.CENTER
PAGE_W, PAGE_H = 595, 842  # A4 in points

# ink, side panel colour, side text colour, side width, side sections
SIDE = ("contact", "skills", "languages", "interests")
STYLES = {
    "classic": {"ink": "111111", "font": "Times New Roman", "centre": True},
    "border": {"ink": "1C2536", "centre": True, "frame": True},
    "navy": {"ink": "1F3A5F", "panel": "24384F", "panel_text": "FFFFFF",
             "side": SIDE, "name_inside": True, "round": True},
    "green": {"ink": "1F5134", "panel": "E3EFE6", "table": True,
              "side": ("skills", "languages", "certifications", "interests")},
    "teal": {"ink": "1D3B4C", "bar": "BFD3CD", "half": True, "round": True,
             "side": ("education", "skills", "certifications", "languages", "interests")},
    "mono": {"ink": "000000", "split_name": True,
             "side": ("contact", "education", "skills", "languages", "interests")},
}
ORDER = ("summary", "skills", "education", "experience", "projects", "achievements",
         "certifications", "languages", "interests", "references", "declaration")


def element(tag, **values):
    item = OxmlElement("w:" + tag)
    for key, value in values.items():
        item.set(qn("w:" + key), str(value))
    return item


def rule(paragraph, colour):
    """Thin line under a paragraph (Word has no plain 'rule' call)."""
    lines = element("pBdr")
    lines.append(element("bottom", val="single", sz=6, space=1, color=colour))
    paragraph._p.get_or_add_pPr().insert_element_before(
        lines, "w:shd", "w:tabs", "w:spacing", "w:ind", "w:jc", "w:rPr")


def shade(paragraph, colour):
    paragraph._p.get_or_add_pPr().insert_element_before(
        element("shd", val="clear", color="auto", fill=colour),
        "w:tabs", "w:spacing", "w:ind", "w:jc", "w:rPr")


class Writer:
    """Adds paragraphs to the page or to one table cell."""
    def __init__(self, place, width, style, ink, text="222222", soft="555555", narrow=False):
        self.place, self.width, self.style = place, width, style
        self.ink, self.text, self.soft, self.narrow = ink, text, soft, narrow
        self.unused = place.paragraphs[0] if hasattr(place, "_tc") else None

    def line(self, before=0, after=1, align=None):
        if self.unused is not None:  # a new cell already has one paragraph
            p, self.unused = self.unused, None
        else:
            p = self.place.add_paragraph()
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.alignment = align
        return p

    def write(self, p, text, size=10.5, colour=None, bold=False, italic=False):
        run = p.add_run(text)
        run.font.size, run.bold, run.italic = Pt(size), bold, italic
        run.font.color.rgb = RGBColor.from_string(colour or self.text)
        return run

    def bullet(self, text):
        p = self.line()
        p.paragraph_format.left_indent = Pt(12)
        p.paragraph_format.first_line_indent = Pt(-10)
        p.paragraph_format.tab_stops.add_tab_stop(Pt(12))
        self.write(p, "\u2022\t" + text)

    def heading(self, text):
        p = self.line(8, 3)
        p.paragraph_format.keep_with_next = True
        self.write(p, text, 11.5, self.ink, bold=True)
        if self.style.get("bar"):
            shade(p, self.style["bar"])
        else:
            rule(p, self.ink)

    def dated(self, left, right, bold):
        p = self.line(3 if bold else 0)
        p.paragraph_format.keep_with_next = bold
        self.write(p, left, bold=bold, italic=not bold,
                   colour=None if bold else self.soft)
        if right:
            p.paragraph_format.tab_stops.add_tab_stop(Pt(self.width), WD_TAB_ALIGNMENT.RIGHT)
            self.write(p, "\t" + right, 10, self.soft)

    def education_table(self, section):
        rows = [("Degree", "College or school", "Year", "Marks")]
        rows += [(e["title"], e["below"], e["date"], e["extra"]) for e in section["entries"]]
        if not any(r[3] for r in rows[1:]):
            rows = [r[:3] for r in rows]
        table = self.place.add_table(len(rows), len(rows[0]))
        table.style = "Table Grid"
        for number, row in enumerate(rows):
            for cell, text in zip(table.rows[number].cells, row):
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(1)
                self.write(p, text, 10, bold=not number)
        self.place.add_paragraph().paragraph_format.space_after = Pt(0)

    def section(self, section):
        self.heading(section["title"])
        kind = section["kind"]
        if kind == "contact":
            for _, text in section["items"]:
                self.write(self.line(2), text, 10)
        elif kind == "text":
            self.write(self.line(), section["items"][0])
        elif kind == "words" and (not self.narrow or len(section["items"]) > 14):
            self.write(self.line(), ", ".join(section["items"]))
        elif kind != "entries":
            for text in section["items"]:
                self.bullet(text)
        elif section["key"] == "education" and self.style.get("table"):
            self.education_table(section)
        else:
            for e in section["entries"]:
                if self.narrow:
                    self.write(self.line(3), e["title"], bold=True)
                    for text in (e["below"], e["date"], e["extra"]):
                        if text:
                            self.write(self.line(), text, 10, self.soft)
                else:
                    self.dated(e["title"], e["date"], True)
                    if e["below"] or e["extra"]:
                        self.dated(e["below"], e["extra"], False)
                for text in e["points"]:
                    self.bullet(text)


def grid(document, widths, colours=(None, None), high=0):
    """A borderless one-row table used as columns.  Returns its cells."""
    table = document.add_table(1, len(widths))
    table.autofit, table.alignment = False, WD_TABLE_ALIGNMENT.LEFT
    settings = table._tbl.tblPr
    settings.append(element("tblInd", w=0, type="dxa"))
    if high:
        table.rows[0]._tr.get_or_add_trPr().append(
            element("trHeight", val=int(high * 20), hRule="atLeast"))
    for column, cell, width, colour in zip(table.columns, table.rows[0].cells, widths, colours):
        column.width = cell.width = Emu(int(width * 12700))
        inner = cell._tc.get_or_add_tcPr()
        if colour:
            inner.append(element("shd", val="clear", color="auto", fill=colour))
        margins = element("tcMar")
        for side in ("top", "left", "bottom", "right"):
            margins.append(element(side, w=60 if side in ("top", "bottom") else 200, type="dxa"))
        inner.append(margins)
    return table.rows[0].cells


def add_photo(writer, data, size, align=CENTRE):
    if data["photo"]:
        p = writer.line(6, 8, align)
        picture = resume_photo.picture(data["photo"], writer.style.get("round", False))
        p.add_run().add_picture(io.BytesIO(picture), width=Pt(size))


def title(writer, data, contact, align=None):
    p = writer.line(0, 0, align)
    size = 24 if len(data["name"]) <= 26 else 17
    first, _, last = data["name"].partition(" ")
    if writer.style.get("split_name") and last:
        writer.write(p, first + " ", size, writer.ink, bold=True)
        writer.write(p, last, size, writer.ink)
    else:
        writer.write(p, data["name"], size, writer.ink, bold=True)
    if data["headline"]:
        writer.write(writer.line(0, 3, align), data["headline"], 12, writer.soft)
    if contact:
        text = "   |   ".join(t for _, t in contact["items"])
        writer.write(writer.line(0, 4, align), text, 10, writer.soft)


def make(data, parts, design):
    style = STYLES[design]
    document = docx.Document()
    page = document.sections[0]
    page.page_width, page.page_height = Pt(PAGE_W), Pt(PAGE_H)
    margin = 0 if style.get("name_inside") else 40
    if style.get("frame"):
        margin = 54
        box = element("pgBorders", offsetFrom="page")
        for side in ("top", "left", "bottom", "right"):
            box.append(element(side, val="single", sz=8, space=24, color=style["ink"]))
        page._sectPr.insert_element_before(box, "w:lnNumType", "w:pgNumType", "w:cols",
                                           "w:docGrid")
    page.left_margin = page.right_margin = Pt(margin)
    page.top_margin = page.bottom_margin = Pt(0 if margin == 0 else max(margin - 4, 36))
    page.header_distance = page.footer_distance = Pt(0)
    normal = document.styles["Normal"]
    normal.paragraph_format.line_spacing = 1.0
    normal.font.name, normal.font.size = style.get("font", "Calibri"), Pt(10.5)
    normal.paragraph_format.space_after = Pt(0)
    width = PAGE_W - 2 * margin
    body = Writer(document, width, style, style["ink"])

    side = style.get("side", ())
    if not side:
        add_photo(body, data, 72)
        title(body, data, parts.get("contact"), CENTRE)
        for key in ORDER:
            if key in parts:
                body.section(parts[key])
    else:
        contact = None if "contact" in side else parts.get("contact")
        if not style.get("name_inside"):
            if data["photo"]:
                left, right = grid(document, (120, width - 120))
                add_photo(Writer(left, 100, style, style["ink"]), data, 92)
                title(Writer(right, width - 140, style, style["ink"]), data, contact)
            else:
                title(body, data, contact)
        rest = [k for k in ORDER if k in parts and k not in side]
        if style.get("half") and "summary" in rest:
            body.section(parts["summary"])
            rest.remove("summary")
        body.line()
        wide = width / 2 if style.get("half") else 178
        left, right = grid(document, (wide, width - wide), (style.get("panel"), None),
                           PAGE_H - 24 if style.get("name_inside") else 0)
        text = style.get("panel_text")
        small = Writer(left, wide - 20, style, text or style["ink"], text or "222222",
                       "D3DCE6" if text else "555555", narrow=True)
        main = Writer(right, width - wide - 20, style, style["ink"],
                      narrow=style.get("half", False))
        if style.get("name_inside"):
            add_photo(small, data, 104)
            title(main, data, None)
        for key in side:
            if key in parts:
                small.section(parts[key])
        for key in rest:
            main.section(parts[key])
        end = document.add_paragraph()  # Word needs a paragraph after a table
        end.paragraph_format.line_spacing = Pt(1)
    document.core_properties.title = data["name"] + " - Resume"
    document.core_properties.author = data["name"]
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()
