"""SQLite setup and connection handling."""
import sqlite3

from flask import current_app, g

import companies
from config import SITE_NAME

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    title            TEXT NOT NULL,
    description      TEXT NOT NULL,
    required_skills  TEXT NOT NULL,
    preferred_skills TEXT NOT NULL DEFAULT '',
    min_experience   REAL NOT NULL DEFAULT 0,
    education        TEXT NOT NULL DEFAULT '',
    created_at       TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at       TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS resumes (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    file_hash      TEXT NOT NULL UNIQUE,
    original_name  TEXT NOT NULL,
    stored_name    TEXT NOT NULL,
    candidate_name TEXT,
    email          TEXT,
    phone          TEXT,
    raw_text       TEXT NOT NULL DEFAULT '',
    status         TEXT NOT NULL DEFAULT 'ok',
    error_message  TEXT,
    created_at     TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS evaluations (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id         INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    resume_id      INTEGER NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
    skill_score    REAL NOT NULL,
    semantic_score REAL NOT NULL,
    overall_score  REAL NOT NULL,
    details_json   TEXT NOT NULL DEFAULT '{}',
    created_at     TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    UNIQUE (job_id, resume_id)
);

CREATE TABLE IF NOT EXISTS companies (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name   TEXT NOT NULL UNIQUE,
    sector TEXT NOT NULL,
    city   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    email         TEXT NOT NULL UNIQUE,
    name          TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL,
    company_id    INTEGER REFERENCES companies(id),
    consent       INTEGER NOT NULL DEFAULT 0,
    resume_id     INTEGER REFERENCES resumes(id) ON DELETE SET NULL,
    created_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS applications (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_id     INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    UNIQUE (user_id, job_id)
);

CREATE TABLE IF NOT EXISTS interests (
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, company_id)
);

CREATE TABLE IF NOT EXISTS activity (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    message    TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS resume_drafts (
    user_id   INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    data_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS messages (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    evaluation_id INTEGER NOT NULL REFERENCES evaluations(id) ON DELETE CASCADE,
    to_email      TEXT NOT NULL,
    user_id       INTEGER REFERENCES users(id) ON DELETE CASCADE,
    kind          TEXT NOT NULL,
    subject       TEXT NOT NULL,
    body          TEXT NOT NULL,
    delivered     INTEGER NOT NULL DEFAULT 0,
    created_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    UNIQUE (evaluation_id, kind)
);

CREATE TABLE IF NOT EXISTS notes (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    evaluation_id INTEGER NOT NULL REFERENCES evaluations(id) ON DELETE CASCADE,
    user_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    sender        TEXT NOT NULL,
    body          TEXT NOT NULL,
    seen          INTEGER NOT NULL DEFAULT 0,
    created_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS human_ranks (
    evaluation_id INTEGER NOT NULL REFERENCES evaluations(id) ON DELETE CASCADE,
    judge         TEXT NOT NULL,
    position      INTEGER NOT NULL,
    PRIMARY KEY (evaluation_id, judge)
);
"""


def get_db():
    """Return one connection per web request."""
    if "db" not in g:
        # Wait, rather than fail, when two people save at the same moment.
        g.db = sqlite3.connect(current_app.config["DATABASE"], timeout=20)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# Columns added after the first version: (table, column, definition)
NEW_COLUMNS = [
    ("jobs", "wanted_achievements", "TEXT NOT NULL DEFAULT ''"),
    ("jobs", "company_id", "INTEGER"),
    ("evaluations", "review_status", "TEXT NOT NULL DEFAULT 'New'"),
    ("evaluations", "notes", "TEXT NOT NULL DEFAULT ''"),
    ("evaluations", "source", "TEXT NOT NULL DEFAULT 'direct'"),
    ("resumes", "company_id", "INTEGER"),
    ("activity", "company_id", "INTEGER"),
    ("companies", "join_code", "TEXT"),
    ("companies", "description", "TEXT NOT NULL DEFAULT ''"),
    ("companies", "founded", "TEXT NOT NULL DEFAULT ''"),
    ("companies", "employees", "TEXT NOT NULL DEFAULT ''"),
    ("companies", "growth", "TEXT NOT NULL DEFAULT ''"),
    ("jobs", "positions", "INTEGER NOT NULL DEFAULT 1"),
    ("jobs", "closed", "INTEGER NOT NULL DEFAULT 0"),
    ("companies", "website", "TEXT NOT NULL DEFAULT ''"),
    ("companies", "locations", "TEXT NOT NULL DEFAULT ''"),
    ("companies", "hiring", "TEXT NOT NULL DEFAULT ''"),
    ("jobs", "salary", "TEXT NOT NULL DEFAULT ''"),
    ("messages", "seen", "INTEGER NOT NULL DEFAULT 0"),
    # 1 = may use the site.  New recruiters start at 0 until their company
    # approves them.  Accounts made before this step stay approved.
    ("users", "approved", "INTEGER NOT NULL DEFAULT 1"),
]


def init_db(path, seed_jobs=True):
    """Create or upgrade the tables.  Safe to run every time the app starts."""
    connection = sqlite3.connect(path)
    try:
        # Lets people read while someone else is saving.
        connection.execute("PRAGMA journal_mode = WAL")
        connection.executescript(SCHEMA)
        for table, column, definition in NEW_COLUMNS:
            existing = {row[1] for row in
                        connection.execute(f"PRAGMA table_info({table})")}
            if column not in existing:
                connection.execute(
                    f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
        # Records made before companies existed go to the first company.
        for table in ("jobs", "resumes", "activity"):
            connection.execute(
                f"UPDATE {table} SET company_id = 1 WHERE company_id IS NULL"
                + (" AND status = 'failed'" if table == "resumes" else ""))
        companies.seed(connection, seed_jobs)
        if seed_jobs:
            companies.add_examples(connection)
            companies.add_industries(connection)
        # Messages sent before the website had its own name.
        connection.execute("UPDATE messages SET body = replace(body, "
                           "'RESUME_AI on behalf of', ? || ' on behalf of')",
                           (SITE_NAME,))
        connection.commit()
    finally:
        connection.close()


def log_activity(db, message, company_id):
    db.execute("INSERT INTO activity (message, company_id) VALUES (?, ?)",
               (message, company_id))
