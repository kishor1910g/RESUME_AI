"""Keep the app dependable: a daily database backup."""
import logging
import os
import sqlite3
from datetime import date

KEEP = 5
log = logging.getLogger("resume_ai")


def backup(path):
    """Copy the database once a day into a backups folder; keep the last few."""
    if not os.path.isfile(path):
        return None
    folder = os.path.join(os.path.dirname(os.path.abspath(path)), "backups")
    target = os.path.join(folder, f"{date.today().isoformat()}.db")
    if os.path.exists(target):
        return target
    try:
        os.makedirs(folder, exist_ok=True)
        source, copy = sqlite3.connect(path), sqlite3.connect(target + ".part")
        try:
            source.backup(copy)
        finally:
            source.close()
            copy.close()
        os.replace(target + ".part", target)
        for old in sorted(f for f in os.listdir(folder)
                          if f.endswith(".db"))[:-KEEP]:
            os.remove(os.path.join(folder, old))
    except (OSError, sqlite3.Error) as error:  # never stop the app for this
        log.warning("Database backup failed: %s", error)
        return None
    return target
