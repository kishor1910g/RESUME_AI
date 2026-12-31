"""Selecting people for interview, and messages between a company's
recruiters and an applicant.  One conversation belongs to one evaluation
(one person for one vacancy), so a company sees only its own."""
from datetime import datetime

from flask import (abort, flash, g, redirect, render_template, request,
                   session, url_for)

import notify
from database import get_db, log_activity

MAX_LENGTH = 1000
NEVER_SENT = "They have no account here, so contact them yourself."


def reachable(db, item):
    """The applicant's account, if this company may write to it: the person
    applied for the job, or agreed that every company may contact them."""
    return db.execute(
        """SELECT id, name, email FROM users WHERE resume_id = ?
           AND role = 'applicant' AND (consent = 1 OR ?)""",
        (item["resume_id"], 1 if item["applied"] else 0)).fetchone()


def send_selected(db, job, item):
    """Put the interview message in the applicant's inbox, only once.
    Returns a short note for the recruiter."""
    user = reachable(db, item)
    if user is None:
        return " " + NEVER_SENT
    company = db.execute("SELECT name FROM companies WHERE id = ?",
                         (job["company_id"],)).fetchone()["name"]
    subject, body = notify.shortlist_text(user["name"], job["title"], company,
                                          bool(item["applied"]))
    made = db.execute(
        """INSERT OR IGNORE INTO messages (evaluation_id, to_email, user_id,
               kind, subject, body) VALUES (?, ?, ?, 'shortlist', ?, ?)""",
        (item["id"], user["email"], user["id"], subject, body)).rowcount
    if not made:
        return " The applicant already has the interview message."
    if notify.send_real(user["email"], subject, body):
        db.execute("UPDATE messages SET delivered = 1 WHERE evaluation_id = ? "
                   "AND kind = 'shortlist'", (item["id"],))
        return " The message is in the applicant's inbox and was emailed."
    return " The message is in the applicant's inbox."


def conversation(db, evaluation_id):
    """The interview message and all notes, oldest first."""
    return db.execute(
        """SELECT 'company' AS sender, subject, body, created_at, 0 AS n
           FROM messages WHERE evaluation_id = ?
           UNION ALL
           SELECT sender, '' AS subject, body, created_at, id AS n
           FROM notes WHERE evaluation_id = ?
           ORDER BY created_at, n""", (evaluation_id, evaluation_id)).fetchall()


def subject_of(row):
    """The subject line of a conversation, as in an email."""
    return (f"Selected for interview: {row['title']}" if row["picked"]
            else f"About your application: {row['title']}")


def unread():
    """How many new messages the signed-in applicant has."""
    if g.user is None or g.user["role"] != "applicant":
        return 0
    return get_db().execute(
        """SELECT (SELECT COUNT(*) FROM messages WHERE user_id = ? AND seen = 0)
                + (SELECT COUNT(*) FROM notes WHERE user_id = ? AND seen = 0
                   AND sender = 'company')""",
        (g.user["id"], g.user["id"])).fetchone()[0]


def mail_date(text, full=False):
    """2:42 PM for today, 31 Dec for this year, and the year if it is older."""
    when = datetime.fromisoformat(text)
    clock = f"{when.hour % 12 or 12}:{when:%M %p}"
    day = f"{when.day} {when:%b}"
    if when.year != datetime.now().year:
        day += f" {when.year}"
    if full:
        return f"{day}, {clock}"
    return clock if when.date() == datetime.now().date() else day


def read_body():
    """The typed message, or None (with a warning) if it cannot be sent."""
    body = request.form.get("body", "").strip()
    if not body:
        flash("Type a message first.", "warning")
    elif len(body) > MAX_LENGTH:
        flash(f"Messages can have at most {MAX_LENGTH} characters.", "warning")
    else:
        return body
    return None


def add_note(db, evaluation_id, user_id, sender, body):
    db.execute("INSERT INTO notes (evaluation_id, user_id, sender, body) "
               "VALUES (?, ?, ?, ?)", (evaluation_id, user_id, sender, body))


def register(app, get_candidate):
    app.jinja_env.globals["unread_messages"] = unread
    app.jinja_env.filters["status_name"] = lambda status: {
        "Shortlisted": "Selected for interview"}.get(status, status)

    app.jinja_env.filters["mail_date"] = mail_date

    # ---- Recruiter ----
    @app.route("/candidates/<int:evaluation_id>/select", methods=["POST"])
    def select_candidate(evaluation_id):
        job, item = get_candidate(evaluation_id)
        db = get_db()
        db.execute("UPDATE evaluations SET review_status = 'Shortlisted' "
                   "WHERE id = ?", (evaluation_id,))
        note = send_selected(db, job, item)
        log_activity(db, f"Selected a candidate for interview: {job['title']}",
                     job["company_id"])
        db.commit()
        flash(f"{item['name']} is selected for interview." + note, "success")
        if request.form.get("back") == "results":
            return redirect(url_for("results", job_id=job["id"]))
        return redirect(url_for("candidate", evaluation_id=evaluation_id))

    @app.route("/candidates/<int:evaluation_id>/message", methods=["POST"])
    def message_candidate(evaluation_id):
        job, item = get_candidate(evaluation_id)
        db = get_db()
        user = reachable(db, item)
        if user is None:
            flash("This person cannot get messages here. " + NEVER_SENT,
                  "warning")
        else:
            body = read_body()
            if body:
                add_note(db, evaluation_id, user["id"], "company", body)
                log_activity(db, f"Message sent about {job['title']}",
                             job["company_id"])
                db.commit()
                flash("Message sent.", "success")
        return redirect(url_for("candidate", evaluation_id=evaluation_id)
                        + "#messages")

    # ---- Applicant ----
    @app.route("/messages")
    def inbox():
        threads = get_db().execute(
            """SELECT e.id, e.review_status, j.title, c.name AS company,
                      MAX(t.created_at) AS latest,
                      SUM(t.sender = 'company' AND t.seen = 0) AS fresh,
                      MAX(t.picked) AS picked
               FROM (SELECT evaluation_id, user_id, created_at, seen,
                            'company' AS sender, 1 AS picked FROM messages
                     UNION ALL
                     SELECT evaluation_id, user_id, created_at, seen, sender, 0
                     FROM notes) t
               JOIN evaluations e ON e.id = t.evaluation_id
               JOIN jobs j ON j.id = e.job_id
               JOIN companies c ON c.id = j.company_id
               WHERE t.user_id = ?
               GROUP BY e.id ORDER BY latest DESC, e.id DESC""",
            (g.user["id"],)).fetchall()
        mails = []
        for row in threads:
            last = conversation(get_db(), row["id"])[-1]
            mails.append({**dict(row), "subject": subject_of(row),
                          "preview": ("You: " if last["sender"] == "applicant"
                                      else "") + " ".join(last["body"].split())})
        return render_template("inbox.html", mails=mails)

    def own_thread(thread_id):
        """The vacancy of a conversation this applicant is part of."""
        row = get_db().execute(
            """SELECT e.id, e.job_id, j.title, j.company_id, c.name AS company,
                      EXISTS (SELECT 1 FROM messages m
                              WHERE m.evaluation_id = e.id) AS picked
               FROM evaluations e JOIN jobs j ON j.id = e.job_id
               JOIN companies c ON c.id = j.company_id
               WHERE e.id = ? AND (EXISTS (SELECT 1 FROM messages m
                       WHERE m.evaluation_id = e.id AND m.user_id = ?)
                   OR EXISTS (SELECT 1 FROM notes n
                       WHERE n.evaluation_id = e.id AND n.user_id = ?))""",
            (thread_id, g.user["id"], g.user["id"])).fetchone()
        if row is None:
            abort(404)
        return row

    @app.route("/messages/<int:thread_id>")
    def thread(thread_id):
        row = own_thread(thread_id)
        db = get_db()
        db.execute("UPDATE messages SET seen = 1 WHERE evaluation_id = ?",
                   (thread_id,))
        db.execute("UPDATE notes SET seen = 1 WHERE evaluation_id = ? "
                   "AND sender = 'company'", (thread_id,))
        db.commit()
        return render_template("thread.html", thread=row,
                               subject=subject_of(row),
                               lines=conversation(db, thread_id),
                               limit=MAX_LENGTH)

    @app.route("/messages/<int:thread_id>/reply", methods=["POST"])
    def reply(thread_id):
        row = own_thread(thread_id)
        body = read_body()
        if body:
            db = get_db()
            add_note(db, thread_id, g.user["id"], "applicant", body)
            log_activity(db, f"New reply from an applicant: {row['title']}",
                         row["company_id"])
            db.commit()
            flash("Reply sent.", "success")
        return redirect(url_for("thread", thread_id=thread_id))
