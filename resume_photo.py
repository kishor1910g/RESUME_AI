"""The optional resume photo: checked, cropped and made small.

Only the picture itself is kept.  Saving it again as a fresh JPEG drops hidden
details such as the place where it was taken."""
import base64
import io
from functools import lru_cache

import pymupdf
from PIL import Image, ImageDraw, ImageOps

MAX_BYTES = 5 * 1024 * 1024
MAX_PIXELS = 50_000_000
SIZE = 420


def read(upload):
    """Return (text to store, error message) for an uploaded photo."""
    data = upload.read(MAX_BYTES + 1)
    if not data:
        return "", None
    if len(data) > MAX_BYTES:
        return "", "The photo is larger than 5 MB."
    try:
        image = Image.open(io.BytesIO(data), formats=("JPEG", "PNG", "WEBP"))
        if image.width * image.height > MAX_PIXELS:
            return "", "The photo is too large. Use a smaller one."
        image = ImageOps.exif_transpose(image).convert("RGBA")
    except Exception:  # damaged or not a picture
        return "", "The photo must be a JPG, PNG or WebP picture."
    plain = Image.new("RGB", image.size, "white")
    plain.paste(image, mask=image.getchannel("A"))
    # Faces are usually near the top, so crop a tall photo from there.
    square = ImageOps.fit(plain, (SIZE, SIZE), Image.LANCZOS, centering=(0.5, 0.25))
    out = io.BytesIO()
    square.save(out, "JPEG", quality=88)
    return base64.b64encode(out.getvalue()).decode("ascii"), None


def picture(text, round_shape):
    """The stored photo as PNG bytes, round or square."""
    image = Image.open(io.BytesIO(base64.b64decode(text))).convert("RGB")
    if round_shape:
        mask = Image.new("L", (image.width * 2, image.height * 2), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, mask.width - 1, mask.height - 1), fill=255)
        image = image.convert("RGBA")
        image.putalpha(mask.resize(image.size, Image.LANCZOS))
    out = io.BytesIO()
    image.save(out, "PNG")
    return out.getvalue()


# ---- Small line symbols for the headings and contact details ----
_PATHS = {
    "phone": "M6 3l4 1 1 5-3 2c1 3 3 5 5 6l2-3 5 1 1 4c-1 2-3 2-5 2C9 20 3 14 3 7c0-2 1-4 3-4z",
    "email": "M3 5h18v14H3zM3 6l9 7 9-7",
    "city": "M12 21c-4-5-7-8-7-12a7 7 0 0 1 14 0c0 4-3 7-7 12zM12 6a3 3 0 1 0 0 6 3 3 0 0 0 0-6z",
    "links": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3 12h18M12 3c-5 5-5 13 0 18M12 3c5 5 5 13 0 18",
    "summary": "M12 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM4 21c1-5 5-6 8-6s7 1 8 6",
    "skills": "M9 7l-5 5 5 5M15 7l5 5-5 5",
    "education": "M2 9l10-5 10 5-10 5zM6 11v5c3 3 9 3 12 0v-5",
    "experience": "M3 7h18v13H3zM8 7V4h8v3M3 13h18",
    "projects": "M3 6h6l2 2h10v11H3z",
    "achievements": "M7 4h10v5a5 5 0 0 1-10 0zM7 6H4a3 3 0 0 0 3 4M17 6h3a3 3 0 0 1-3 4M12 14v4M8 21h8M9 18h6",
    "certifications": "M12 3a6 6 0 1 0 0 12 6 6 0 0 0 0-12zM8.5 14L7 22l5-3 5 3-1.500-8",
    "languages": "M4 4h16v12H9l-5 4zM8 9h8M8 12h5",
    "interests": "M12 20C5 15 3 12 3 8.500A4.500 4.500 0 0 1 12 6a4.500 4.500 0 0 1 9 2.500c0 3.500-2 6.500-9 11.500z",
    "references": "M9 5a3.500 3.500 0 1 0 0 7 3.500 3.500 0 0 0 0-7zM2 20c1-4 4-5 7-5s6 1 7 5M16 5.500a3 3 0 0 1 0 6M18 15c2 .6 3.500 2 4 5",
    "declaration": "M6 3h9l4 4v14H6zM9 13h7M9 17h7",
}
_PATHS["contact"] = _PATHS["phone"]


@lru_cache(maxsize=128)
def symbol(name, colour):
    """A symbol as PNG bytes; colour is a hex text such as 1F3A5F."""
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" '
           f'viewBox="0 0 24 24"><path d="{_PATHS[name]}" fill="none" '
           f'stroke="#{colour}" stroke-width="2"/></svg>')
    with pymupdf.open(stream=svg.encode(), filetype="svg") as drawing:
        return drawing[0].get_pixmap(alpha=True).tobytes("png")
