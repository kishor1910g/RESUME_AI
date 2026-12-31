"""Small line icons, drawn in the page so nothing is downloaded."""
from markupsafe import Markup

_PATHS = {
    "moon": "M20 14.500A8.500 8.500 0 019.500 4 8.500 8.500 0 1020 14.500z",
    "sun": "M12 8a4 4 0 100 8 4 4 0 000-8zM12 2v2.500M12 19.500V22M2 12h2.500M19.500 12H22M5 5l1.700 1.700M17.300 17.300L19 19M5 19l1.700-1.700M17.300 6.700L19 5",
    "home": "M3 11l9-8 9 8M5 10v10h14V10M10 20v-6h4v6",
    "briefcase": "M3 7h18v13H3zM8 7V4h8v3M3 13h18",
    "plus": "M12 5v14M5 12h14",
    "info": "M12 3a9 9 0 100 18 9 9 0 000-18zM12 11v6M12 7.5v.5",
    "help": "M4 4h16v12H9l-5 4zM9.5 8.5a2.5 2.5 0 115 0c0 1.5-2.5 1.5-2.5 3",
    "user": "M12 4a4 4 0 100 8 4 4 0 000-8zM4 21c1-5 5-6 8-6s7 1 8 6",
    "users": "M9 5a3.5 3.5 0 100 7 3.5 3.5 0 000-7zM2 20c1-4 4-5 7-5s6 1 7 5M16 5.5a3 3 0 010 6M18 15c2 .6 3.500 2 4 5",
    "building": "M4 21V3h10v18M14 9h6v12M2 21h20M7 7h4M7 11h4M7 15h4",
    "file": "M6 3h9l4 4v14H6zM14 3v5h5M9 13h7M9 17h7",
    "upload": "M12 16V4M7 9l5-5 5 5M4 17v3h16v-3",
    "chart": "M4 20V10M10 20V4M16 20v-7M2 20h20",
    "check": "M4 12.500l5 5L20 6.500",
    "code": "M9 7l-5 5 5 5M15 7l5 5-5 5",
    "folder": "M3 6h6l2 2h10v11H3z",
    "cap": "M2 9l10-5 10 5-10 5zM6 11v5c3 3 9 3 12 0v-5",
    "ribbon": "M12 3a6 6 0 100 12 6 6 0 000-12zM8.500 14L7 22l5-3 5 3-1.500-8",
    "trophy": "M7 4h10v5a5 5 0 01-10 0zM7 6H4a3 3 0 003 4M17 6h3a3 3 0 01-3 4M12 14v4M8 21h8M9 18h6",
    "clock": "M12 3a9 9 0 100 18 9 9 0 000-18zM12 7v5l4 2",
    "key": "M8 11a4 4 0 100 8 4 4 0 000-8zM11 12l9-9M16 7l3 3",
    "shield": "M12 3l8 3v6c0 5-3.500 8-8 9-4.500-1-8-4-8-9V6zM8.500 12l2.500 2.500 4.500-5",
    "alert": "M12 3l10 18H2zM12 10v5M12 17.500v.5",
    "chat": "M4 4h16v12H9l-5 4zM8 9h8M8 12h5",
    "heart": "M12 20C5 15 3 12 3 8.500A4.500 4.500 0 0112 6a4.500 4.500 0 019 2.500c0 3.500-2 6.500-9 11.500z",
    "send": "M3 11l18-8-8 18-2-8z",
}


def icon(name):
    return Markup('<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">'
                  '<path d="{}"/></svg>').format(_PATHS[name])


def head(name, title, note):
    """A block title: symbol, name and a short line on what the block is for."""
    return Markup('<div class="block-head"><span class="ico">{}</span>'
                  '<div><h2>{}</h2><small>{}</small></div></div>'
                  ).format(icon(name), title, note)
