"""Draw a resume as a PDF in one of six designs.

Every design is made from the same parts: a heading area and one or two
columns.  Each column flows on to the next page when it is full."""
import io
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Flowable, Paragraph, Table, TableStyle

import resume_photo

W, H = A4
SANS = ("Helvetica", "Helvetica-Bold", "Helvetica-Oblique")
SERIF = ("Times-Roman", "Times-Bold", "Times-Italic")


def png(data):
    return ImageReader(io.BytesIO(data))


def flat(rows, widths, extra=(), top=0):
    table = Table(rows, colWidths=widths, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), top), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"), *extra]))
    return table


class Heading(Flowable):
    """A section title: 'rule' (line below), 'bar' (tinted bar) or 'plain'."""
    def __init__(self, look, key, text, first):
        super().__init__()
        self.look, self.key, self.text = look, key, text
        self.spaceBefore, self.spaceAfter = 0 if first else look["gap"], 5
        self.high = {"bar": 21, "rule": 17, "plain": 14}[look["head"]]

    def wrap(self, width, _height):
        self.wide = width
        return width, self.high

    def draw(self):
        c, look = self.canv, self.look
        x, base = 0, 5 if look["head"] == "rule" else 3
        if look["head"] == "bar":
            c.setFillColor(look["tint"])
            c.roundRect(0, 0, self.wide, self.high, 5, stroke=0, fill=1)
            x, base = 8, 6.5
        if look["symbols"]:
            c.drawImage(png(resume_photo.symbol(self.key, look["ink"])),
                        x, base - 2.5, 13, 13, mask="auto")
            x += 19
        c.setFillColor(colors.HexColor("#" + look["ink"]))
        c.setFont(look["fonts"][1], look["head_size"])
        c.drawString(x, base, self.text)
        if look["head"] == "rule":
            c.setStrokeColor(look["line"])
            c.setLineWidth(0.8)
            c.line(0, 0, self.wide, 0)


class Rail(Flowable):
    """Something beside a vertical timeline, with a dot when an entry starts."""
    def __init__(self, inner, dot, look):
        super().__init__()
        self.inner, self.dot, self.look = inner, dot, look
        self.lead = inner.getSpaceBefore() + (4 if dot else 0)

    def wrap(self, width, height):
        _, high = self.inner.wrapOn(self.canv, width - 16, height)
        return width, high + self.lead

    def split(self, width, height):
        parts = self.inner.splitOn(self.canv, width - 16, height - self.lead)
        return [Rail(p, self.dot and not n, self.look) for n, p in enumerate(parts)]

    def draw(self):
        ink = colors.HexColor("#" + self.look["ink"])
        c, high = self.canv, self.inner.wrapOn(self.canv, self._fixedWidth - 16, H)[1]
        c.setStrokeColor(ink)
        c.setFillColor(ink)
        c.setLineWidth(0.8)
        starts = self.dot and self.inner.getSpaceBefore() < 2  # the first entry
        c.line(3, 0, 3, high - 7 if starts else high + self.lead)
        if self.dot:
            c.circle(3, high - 7, 2.4, stroke=0, fill=1)
        self.inner.drawOn(c, 16, 0)


def look(ink, *, fonts=SANS, text="222222", grey="555555", head="rule", line=None,
         tint=None, symbols=False, size=9.8, head_size=11, gap=11):
    """Everything that decides how one column is styled."""
    dark, soft = colors.HexColor("#" + text), colors.HexColor("#" + grey)

    def style(name, font, **more):
        return ParagraphStyle(name, **{"fontName": fonts[font], "fontSize": size,
                                       "leading": size * 1.36, "textColor": dark, **more})
    return {
        "ink": ink, "fonts": fonts, "head": head, "symbols": symbols, "gap": gap,
        "head_size": head_size, "line": colors.HexColor("#" + (line or ink)),
        "tint": colors.HexColor("#" + (tint or "FFFFFF")),
        "body": style("body", 0), "bold": style("bold", 1),
        "date": style("date", 0, alignment=2, textColor=soft),
        "soft": style("soft", 0, textColor=soft),
        "italic": style("italic", 2, textColor=soft),
        "bullet": style("bullet", 0, leftIndent=12, bulletIndent=2, spaceBefore=1.5),
        "size": size}


def para(text, style, before=None):
    if before is not None:
        style = ParagraphStyle(style.name, parent=style, spaceBefore=before)
    bullet = "\u2022" if style.name == "bullet" else None
    return Paragraph(escape(text), style, bulletText=bullet)


def dated(left, date, lk, width, before):
    """Bold text with a date at the right edge."""
    if not date:
        return para(left, lk["bold"], before)
    row = flat([[para(left, lk["bold"]), para(date, lk["date"])]],
               [width * 0.68, width * 0.32])
    row.spaceBefore = before
    return row


def entries(section, lk, width, mode):
    """Education, experience and projects.  mode: normal, narrow (dates on
    their own line), left (dates in a left column), rail (timeline), table."""
    out = []
    if mode == "table" and section["key"] == "education":
        rows = [("Degree", "College or school", "Year", "Marks")]
        rows += [(e["title"], e["below"], e["date"], e["extra"]) for e in section["entries"]]
        if not any(r[3] for r in rows[1:]):
            rows = [r[:3] for r in rows]
        share = (0.33, 0.33, 0.19, 0.15) if len(rows[0]) == 4 else (0.4, 0.38, 0.22)
        cells = [[para(t, lk["bold" if not n else "body"]) for t in r]
                 for n, r in enumerate(rows)]
        return [flat(cells, [width * s for s in share], [
            ("GRID", (0, 0), (-1, -1), 0.6, lk["line"]),
            ("BACKGROUND", (0, 0), (-1, 0), lk["tint"]),
            ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4)], top=3)]
    for number, e in enumerate(section["entries"]):
        before = 7 if number else 1
        if mode == "left":
            side = width * 0.29
            about = [para(t, lk["soft"]) for t in (e["below"], e["extra"]) if t]
            first = [para(e["date"], lk["bold"])] if e["date"] else []
            points = [para(t, lk["bullet"]) for t in e["points"]]
            row = flat([[first + about, [para(e["title"], lk["bold"])] + points[:2]]],
                       [side, width - side])
            row.spaceBefore = before
            out.append(row)
            out += [flat([["", p]], [side, width - side], top=1) for p in points[2:]]
            continue
        if mode == "narrow":
            block = [para(e["title"], lk["bold"], before)]
            block += [para(t, lk["soft"]) for t in (e["below"], e["date"], e["extra"]) if t]
        else:
            wide = width - (16 if mode == "rail" else 0)
            block = [dated(e["title"], e["date"], lk, wide, before)]
            if e["below"] or e["extra"]:
                line = dated(e["below"], e["extra"], {**lk, "bold": lk["italic"]}, wide, 0)
                block.append(line)
        block += [para(t, lk["bullet"]) for t in e["points"]]
        if mode == "rail":
            block = [Rail(b, not n, lk) for n, b in enumerate(block)]
        out += block
    return out


def column(sections, order, lk, width, mode="normal", grid=0):
    """The flowables of one column.  grid: skills side by side, this many."""
    out = []
    for key in order:
        section = sections.get(key)
        if not section:
            continue
        out.append(Heading(lk, key, section["title"], not out))
        if section["kind"] == "contact":
            for symbol, text in section["items"]:
                picture = Symbol(symbol, lk)
                row = flat([[picture, para(text, lk["body"])]], [18, width - 18])
                row.spaceBefore = 4
                out.append(row)
        elif section["kind"] == "entries":
            out += entries(section, lk, width, mode)
        elif section["kind"] == "text":
            out.append(para(section["items"][0], lk["body"]))
        elif key == "skills" and grid and len(section["items"]) > 3:
            cells = [para(t, lk["bullet"]) for t in section["items"]]
            cells += [""] * (-len(cells) % grid)
            out.append(flat([cells[n:n + grid] for n in range(0, len(cells), grid)],
                            [width / grid] * grid, top=1))
        elif section["kind"] == "words" and (mode in ("normal", "left")
                                             or len(section["items"]) > 14):
            out.append(para(", ".join(section["items"]), lk["body"]))
        else:
            out += [para(t, lk["bullet"]) for t in section["items"]]
    return out


class Symbol(Flowable):
    def __init__(self, name, lk):
        super().__init__()
        self.name, self.lk = name, lk

    def wrap(self, *_):
        return 11, 12

    def draw(self):
        self.canv.drawImage(png(resume_photo.symbol(self.name, self.lk["ink"])),
                            0, 0, 11, 11, mask="auto")


def pour(canvas, items, x, width, top, bottom):
    """Place items from the front of the list until the space is full."""
    y = top
    while items:
        item = items[0]
        before = item.getSpaceBefore() if y < top else 0
        room = y - before - bottom
        high = item.wrapOn(canvas, width, max(room, 1))[1]
        need = high
        if isinstance(item, Heading) and len(items) > 1:
            after = items[1].wrapOn(canvas, width, H)[1]
            need += item.spaceAfter + items[1].getSpaceBefore() + min(after, 40)  # never leave a title alone
        if need > room and y < top or high > room:
            parts = item.splitOn(canvas, width, room) if room > 25 else []
            if len(parts) > 1:
                items[:1] = parts
                continue
            if y < top:
                return y
        item._fixedWidth = width
        item.drawOn(canvas, x, y - before - high)
        y -= before + high + item.getSpaceAfter()
        items.pop(0)
    return y


def put(canvas, items, x, width, top):
    """Heading area: place everything and return the y below it."""
    return pour(canvas, items, x, width, top, 40)


def name_block(data, lk, size, align=0, colour=None, soft=None, serif=SANS):
    ink = colors.HexColor("#" + (colour or lk["ink"]))
    words = len(data["name"])
    size = size if words <= 24 else max(15, size * 24 / words)
    out = [Paragraph(escape(data["name"]), ParagraphStyle(
        "name", fontName=serif[1], fontSize=size, leading=size * 1.16,
        textColor=ink, alignment=align))]
    if data["headline"]:
        out.append(Paragraph(escape(data["headline"]), ParagraphStyle(
            "headline", fontName=serif[0], fontSize=11.5, leading=16, alignment=align,
            spaceBefore=2, textColor=colors.HexColor("#" + (soft or "444444")))))
    return out


def contact_row(pairs, lk, width, per_line=2):
    """Contact details with symbols, a few on each line."""
    cells = []
    for name, text in pairs:
        cells += [Symbol(name, lk), para(text, lk["body"])]
    cells += [""] * (-len(cells) % (per_line * 2))
    each = width / per_line
    return flat([cells[n:n + per_line * 2] for n in range(0, len(cells), per_line * 2)],
                [16, each - 16] * per_line, top=3)


def photo(canvas, data, x, y, size, round_shape, frame=None):
    if frame:
        canvas.setFillColor(colors.white)
        canvas.setStrokeColor(colors.HexColor("#" + frame))
        canvas.setLineWidth(1.4)
        if round_shape:
            canvas.circle(x + size / 2, y + size / 2, size / 2 + 2, stroke=1, fill=1)
        else:
            canvas.rect(x - 4, y - 4, size + 8, size + 8, stroke=1, fill=1)
    canvas.drawImage(png(resume_photo.picture(data["photo"], round_shape)),
                     x, y, size, size, mask="auto")


MAIN = ("summary", "education", "experience", "projects", "certifications",
        "achievements", "references", "declaration")
ALL = ("summary", "skills", "education", "experience", "projects", "achievements",
       "certifications", "languages", "interests", "references", "declaration")


def pages(canvas, columns, top, bottom, background=None):
    """Fill the columns [(items, x, width, top)] page by page."""
    first = True
    while True:
        for items, x, width, start in columns:
            pour(canvas, items, x, width, start if first else top, bottom)
        canvas.showPage()
        if not any(items for items, *_ in columns):
            return
        first = False
        if background:
            background()


def navy(c, data, parts):
    side = 178

    def paint():
        c.setFillColor(colors.HexColor("#24384F"))
        c.rect(0, 0, side, H, stroke=0, fill=1)
    paint()
    lk = look("1F3A5F", symbols=True)
    pale = look("FFFFFF", text="F2F5F8", grey="D3DCE6", line="8FA3B8", size=9.4)
    top = H - 42
    if data["photo"]:
        photo(c, data, 34, H - 146, 110, True, "FFFFFF")
        top = H - 176
    width = W - side - 56
    y = put(c, name_block(data, lk, 27), side + 26, width, H - 34)
    c.setStrokeColor(lk["line"])
    c.line(side + 26, y - 8, W - 30, y - 8)
    pages(c, [(column(parts, MAIN, lk, width), side + 26, width, y - 22),
              (column(parts, ("contact", "skills", "languages", "interests"), pale,
                      side - 38, "narrow"), 20, side - 38, top)], H - 40, 34, paint)


def green(c, data, parts):
    side, tint = 180, "E3EFE6"
    lk = look("1F5134", symbols=True, tint=tint, line="7FA38D")
    small = look("1F5134", symbols=True, line="7FA38D", size=9.4)
    x, width = side + 22, W - side - 50
    if data["photo"]:
        photo(c, data, 38, H - 144, 108, False, "1F5134")
    head_x, head_w = (x, width) if data["photo"] else (30, W - 60)
    y = put(c, name_block(data, lk, 28), head_x, head_w, H - 32)
    c.setStrokeColor(lk["line"])
    c.line(head_x, y - 6, W - 28, y - 6)
    y = put(c, [contact_row(parts["contact"]["items"], lk, head_w)], head_x, head_w, y - 12)
    top = min(y - 14, H - 164 if data["photo"] else H)

    def paint(high=H):
        c.setFillColor(colors.HexColor("#" + tint))
        c.rect(0, 0, side, high, stroke=0, fill=1)
    paint(top)
    pages(c, [(column(parts, ("summary", "education", "experience", "projects", "achievements",
                              "references", "declaration"), lk, width, "table"),
               x, width, top - 12),
              (column(parts, ("skills", "languages", "certifications", "interests"), small,
                      side - 46, "narrow"), 28, side - 46, top - 12)], H - 36, 32, paint)


def teal(c, data, parts):
    lk = look("1D3B4C", head="bar", tint="BFD3CD", symbols=True, gap=12)
    full, half = W - 72, (W - 72 - 26) / 2
    has = bool(data["photo"])
    x = 170 if has else 36
    probe = name_block(data, lk, 27, soft="1F6F73")
    row = contact_row(parts["contact"]["items"], lk, W - x - 36)
    high = 34 + sum(p.wrapOn(c, W - x - 36, H)[1] for p in probe) + row.wrapOn(c, W - x - 36, H)[1] + 34
    high = max(high, 148 if has else 0)
    c.setFillColor(colors.HexColor("#F2F5F3"))
    c.rect(0, H - high, W, high, stroke=0, fill=1)
    if has:
        photo(c, data, 42, H - high / 2 - 52, 104, True)
    y = put(c, probe, x, W - x - 36, H - 30)
    c.setStrokeColor(colors.HexColor("#B9C6C2"))
    c.line(x, y - 7, W - 36, y - 7)
    put(c, [row], x, W - x - 36, y - 12)
    y = put(c, column(parts, ("summary",), lk, full), 36, full, H - high - 16)
    top = y - 14

    def paint():
        c.setFillColor(colors.HexColor("#2B5166"))
        c.rect(0, 0, W, 14, stroke=0, fill=1)
    paint()
    c.setStrokeColor(colors.HexColor("#B9C6C2"))
    c.line(W / 2, top, W / 2, 34)
    pages(c, [(column(parts, ("education", "skills", "certifications", "languages",
                              "interests"), lk, half, "narrow"), 36, half, top),
              (column(parts, ("experience", "projects", "achievements", "references",
                              "declaration"), lk, half, "narrow"),
               W / 2 + 13, half, top)], H - 40, 34, paint)


def classic(c, data, parts):
    lk = look("111111", fonts=SERIF, text="1A1A1A", grey="333333", line="9A9A9A",
              size=10.6, head_size=12, gap=9)
    x, width = 46, W - 92
    has = bool(data["photo"])
    inner = width - 156 if has else width
    left = x + 78 if has else x
    middle = ParagraphStyle("middle", parent=lk["body"], alignment=1)
    lines = [i[1] for i in parts["contact"]["items"] if i[0] != "links"]
    links = [i[1] for i in parts["contact"]["items"] if i[0] == "links"]
    block = name_block(data, lk, 22, 1, serif=SERIF)
    block += [Paragraph(escape("  |  ".join(t)), middle) for t in (lines, links) if t]
    y = put(c, block, left, inner, H - 34)
    if has:
        photo(c, data, W - 46 - 70, H - 32 - 70, 70, False)
        y = min(y, H - 104)
    c.setStrokeColor(lk["line"])
    c.line(x, y - 6, W - x, y - 6)
    pages(c, [(column(parts, ALL, lk, width), x, width, y - 16)], H - 42, 38)


def border(c, data, parts):
    lk = look("1C2536", symbols=False, head_size=12, gap=10, line="1C2536", size=9.6)
    x, width = 58, W - 116

    def paint():
        c.setStrokeColor(lk["line"])
        c.setLineWidth(1)
        c.rect(30, 30, W - 60, H - 60, stroke=1, fill=0)
    paint()
    top = H - 50
    if data["photo"]:
        photo(c, data, W / 2 - 34, H - 112, 68, True, "1C2536")
        top = H - 120
    y = put(c, name_block(data, lk, 29, 1), x, width, top)
    pairs = parts["contact"]["items"]
    c.line(x, y - 10, W - x, y - 10)
    each = 3 if max(len(t) for _, t in pairs) < 27 else 2
    y = put(c, [contact_row(pairs, lk, width, each)], x, width, y - 14)
    c.line(x, y - 7, W - x, y - 7)
    order = ("summary", "education", "experience", "projects", "skills", "achievements",
             "certifications", "languages", "interests", "references", "declaration")
    pages(c, [(column(parts, order, lk, width, "left", 3), x, width, y - 22)],
          H - 50, 40, paint)


def mono(c, data, parts):
    lk = look("000000", text="333333", line="000000")
    plain = look("000000", text="333333", head="plain", symbols=False, size=9.6, gap=14)
    side, x = 166, 34 + 166 + 26
    width, room = W - x - 34, W - 68 - (92 if data["photo"] else 0)
    first, _, last = data["name"].partition(" ")
    size = 30 if len(data["name"]) <= 22 else max(16, 30 * 22 / len(data["name"]))
    name = Paragraph(f'<font name="Helvetica-Bold">{escape(first)}</font> {escape(last)}',
                     ParagraphStyle("name", fontName="Helvetica", fontSize=size,
                                    leading=size * 1.16, textColor=colors.black))
    y = put(c, [name] + name_block(data, lk, 10, soft="222222")[1:], 34, room, H - 44)
    if data["photo"]:
        photo(c, data, W - 34 - 80, H - 40 - 80, 80, False)
        y = min(y, H - 122)
    pages(c, [(column(parts, ("summary", "experience", "projects", "achievements",
                              "certifications", "references", "declaration"), lk, width,
                      "rail"), x, width, y - 24),
              (column(parts, ("contact", "education", "skills", "languages", "interests"),
                      plain, side, "narrow"), 34, side, y - 24)], H - 44, 36)


DESIGNS = {"classic": classic, "navy": navy, "green": green, "teal": teal,
           "border": border, "mono": mono}


def make(data, parts, design, subject=""):
    buffer = io.BytesIO()
    canvas = Canvas(buffer, pagesize=A4, invariant=1)
    canvas.setTitle(data["name"] + " - Resume")
    canvas.setAuthor(data["name"])
    canvas.setSubject(subject)
    DESIGNS[design](canvas, data, parts)
    canvas.save()
    return buffer.getvalue()
