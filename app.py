"""RESUME_AI - Flask application."""
import io
import os
import secrets
import threading

from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.datastructures import FileStorage

import config
import help_answers
import icons
import portal
import upkeep
import sample_data
import screening
import services
from ai_engine.achievements import KINDS, label
from ai_engine.ranking_engine import GROUPS, group_for
from ai_engine.semantic_matcher import SemanticMatcher
from database import close_db, get_db, init_db, log_activity
from job_form import JOB_FIELDS, validate_job
from job_presets import PRESETS
from text_utils import split_skills



def get_job_or_404(job_id):
    job = get_db().execute("SELECT * FROM jobs WHERE id = ?",
                           (job_id,)).fetchone()
    if job is None:
        abort(404)
    return job


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(config)
    # A new key at every start: old sign-ins end, so the app always opens
    # on the sign-in page.
    app.config["SECRET_KEY"] = secrets.token_hex(32)
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["REPORT_FOLDER"], exist_ok=True)
    if not app.config.get("TESTING"):
        upkeep.backup(app.config["DATABASE"])  # before any upgrade
    init_db(app.config["DATABASE"], app.config.get("SEED_JOBS", True))
    app.teardown_appcontext(close_db)
    app.jinja_env.filters["skills"] = split_skills
    app.jinja_env.filters["achievement"] = label
    app.jinja_env.globals.update(KINDS=KINDS, GROUPS=GROUPS, PRESETS=PRESETS,
                                 icon=icons.icon, head=icons.head,
                                 help_answers=help_answers.for_role)
    app.config.setdefault("MATCHER", SemanticMatcher())
    app.config.setdefault("SITE_CODE",
                          os.environ.get("RESUME_AI_SITE_CODE", ""))
    app.config.update(SESSION_COOKIE_SAMESITE="Lax")
    if not app.config.get("TESTING"):
        # Load the AI model now so the first application is not slow.
        threading.Thread(target=lambda: app.config["MATCHER"].method,
                         daemon=True).start()

    # ---- Security: block forged form submissions (CSRF) ----
    def csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(16)
        return session["csrf_token"]

    app.jinja_env.globals["csrf_token"] = csrf_token
    app.jinja_env.globals.update(
        site_name=config.SITE_NAME, site_parts=config.SITE_NAME_PARTS,
        # A changed look is loaded at once, without Ctrl + F5.
        style_version=int(max(os.path.getmtime(
            os.path.join(app.static_folder, folder, name))
            for folder, name in (("css", "style.css"), ("css", "style-dark.css"),
                                 ("js", "main.js"), ("js", "scene3d.js")))),
        # Day mode unless this browser chose dark mode with the menu button.
        theme=lambda: "dark" if request.cookies.get("theme") == "dark" else "light")

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            sent = request.form.get("csrf_token", "")
            expected = session.get("csrf_token", "")
            if not expected or not secrets.compare_digest(
                    sent.encode(), expected.encode()):
                if "text/html" not in request.headers.get("Accept", ""):
                    abort(400)
                # A person using an old copy of a page: nothing is done.
                flash("That page was out of date, so nothing was sent. "
                      "Please try again.", "warning")
                return redirect(url_for("dashboard"))

    @app.after_request
    def fresh_pages(response):
        """The Back button must not show a page with an old form token."""
        if response.mimetype == "text/html":
            response.headers["Cache-Control"] = "no-store"
        return response

    portal.register(app, get_job_or_404)
    screening.register(app, get_job_or_404)

    @app.route("/how-it-works")
    def how_it_works():
        return render_template("how.html")

    @app.route("/demo", methods=["POST"])
    def demo():
        """One click: a sample job with fictional resumes."""
        db = get_db()
        company = g.user["company_id"]
        job = db.execute("SELECT * FROM jobs WHERE title = ? AND company_id = ?",
                         (sample_data.JOB["title"], company)).fetchone()
        if job is None:
            cursor = db.execute(
                f"INSERT INTO jobs (company_id, {', '.join(JOB_FIELDS)}) "
                f"VALUES (?, {', '.join('?' * len(JOB_FIELDS))})",
                [company] + [sample_data.JOB.get(name, "") for name in JOB_FIELDS])
            db.commit()
            job = get_job_or_404(cursor.lastrowid)
        done = db.execute("SELECT 1 FROM evaluations WHERE job_id = ?",
                          (job["id"],)).fetchone()
        if done:
            services.refresh_samples(db, job, sample_data.files(),
                                     app.config["UPLOAD_FOLDER"], app.config["MATCHER"])
        for name, content in ([] if done else sample_data.files()):
            services.process_upload(
                db, job, FileStorage(io.BytesIO(content), filename=name),
                app.config["UPLOAD_FOLDER"], app.config["MATCHER"])
        flash("Sample job and fictional resumes are ready.", "success")
        return redirect(url_for("results", job_id=job["id"]))

    # ---- Pages ----
    @app.route("/")
    def dashboard():
        if g.user is None:
            return portal.sign_in_page()
        if g.user["role"] == "applicant":
            return redirect(url_for("me"))
        if g.user["role"] == "company":
            return redirect(url_for("team"))
        db = get_db()
        company = g.user["company_id"]

        def count(sql):
            return db.execute(sql, (company,)).fetchone()[0]

        mine = ("FROM evaluations e JOIN jobs j ON j.id = e.job_id "
                "WHERE j.company_id = ?")
        stats = {
            "resumes": count("SELECT COUNT(DISTINCT e.resume_id) " + mine),
            "jobs": count("SELECT COUNT(*) FROM jobs WHERE company_id = ?"),
            "applications": count(
                "SELECT COUNT(*) FROM applications a JOIN jobs j "
                "ON j.id = a.job_id WHERE j.company_id = ?"),
            "interested": count(
                "SELECT COUNT(*) FROM interests WHERE company_id = ?"),
            "failed": count("SELECT COUNT(*) FROM resumes "
                            "WHERE status = 'failed' AND company_id = ?"),
        }
        groups = dict.fromkeys(GROUPS, 0)
        for row in db.execute("SELECT e.overall_score, e.skill_score " + mine,
                              (company,)):
            groups[group_for(row["overall_score"], row["skill_score"])] += 1
        latest = db.execute(
            "SELECT e.job_id AS id " + mine + " ORDER BY e.id DESC LIMIT 1",
            (company,)).fetchone() or db.execute(
            "SELECT id FROM jobs WHERE company_id = ? ORDER BY id DESC",
            (company,)).fetchone()
        top = db.execute(
            """SELECT e.id, j.title, e.overall_score, r.original_name,
                      COALESCE((SELECT name FROM users WHERE resume_id = r.id
                                LIMIT 1), r.candidate_name) AS candidate_name
               FROM evaluations e
               JOIN resumes r ON r.id = e.resume_id
               JOIN jobs j ON j.id = e.job_id
               WHERE j.company_id = ?
               ORDER BY e.overall_score DESC LIMIT 5""", (company,)).fetchall()
        activity = db.execute(
            "SELECT * FROM activity WHERE company_id = ? ORDER BY id DESC LIMIT 8",
            (company,)).fetchall()
        return render_template("dashboard.html", stats=stats, top=top,
                               groups=groups, latest=latest,
                               activity=activity)

    @app.route("/jobs")
    def jobs():
        rows = get_db().execute(
            "SELECT * FROM jobs WHERE company_id = ? ORDER BY id DESC",
            (g.user["company_id"],)).fetchall()
        return render_template("jobs.html", jobs=rows)

    @app.route("/jobs/new", methods=["GET", "POST"])
    def create_job():
        data, errors = {}, []
        if request.method == "POST":
            data, errors = validate_job(request.form)
            if not errors:
                db = get_db()
                cursor = db.execute(
                    f"INSERT INTO jobs (company_id, {', '.join(JOB_FIELDS)}) "
                    f"VALUES (?, {', '.join('?' * len(JOB_FIELDS))})",
                    [g.user["company_id"]] + [data[name] for name in JOB_FIELDS])
                log_activity(db, f"Created job profile: {data['title']}",
                             g.user["company_id"])
                db.commit()
                flash("Job profile created.", "success")
                return redirect(url_for("job_detail", job_id=cursor.lastrowid))
        return render_template("create_job.html", job=data, errors=errors,
                               editing=False)

    @app.route("/jobs/<int:job_id>")
    def job_detail(job_id):
        return render_template("job_detail.html", job=get_job_or_404(job_id))

    @app.route("/jobs/<int:job_id>/edit", methods=["GET", "POST"])
    def edit_job(job_id):
        data, errors = dict(get_job_or_404(job_id)), []
        if request.method == "POST":
            data, errors = validate_job(request.form)
            if not errors:
                db = get_db()
                assignments = ", ".join(f"{n} = ?" for n in JOB_FIELDS)
                db.execute(
                    f"UPDATE jobs SET {assignments}, "
                    "updated_at = datetime('now', 'localtime') WHERE id = ?",
                    [data[name] for name in JOB_FIELDS] + [job_id])
                # Old scores no longer apply, so score again right away.
                services.rescore_job(db, get_job_or_404(job_id),
                                     app.config["MATCHER"])
                log_activity(db, f"Updated job profile: {data['title']}",
                             g.user["company_id"])
                db.commit()
                flash("Job profile updated.", "success")
                return redirect(url_for("job_detail", job_id=job_id))
        return render_template("create_job.html", job=data, errors=errors,
                               editing=True)

    @app.route("/jobs/<int:job_id>/delete", methods=["POST"])
    def delete_job(job_id):
        job = get_job_or_404(job_id)
        db = get_db()
        db.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
        services.remove_orphans(db, app.config["UPLOAD_FOLDER"])
        log_activity(db, f"Deleted job profile: {job['title']}",
                     g.user["company_id"])
        db.commit()
        flash("Job profile deleted.", "success")
        return redirect(url_for("jobs"))

    # ---- Friendly error pages ----
    messages = {
        403: "This page is for a different kind of account.",
        400: "The form expired or was invalid. Go back, refresh and retry.",
        404: "That page or record does not exist.",
        413: "The upload is too large.",
        500: "Something went wrong. Check the Command Prompt window.",
    }

    def show_error(error):
        code = getattr(error, "code", 500)
        return render_template("error.html", code=code,
                               message=messages[code]), code

    for status in messages:
        app.register_error_handler(status, show_error)

    return app


if __name__ == "__main__":
    print("RESUME_AI is running at http://127.0.0.1:5000  (Ctrl+C to stop)")
    create_app().run(host="127.0.0.1", port=5000, debug=False)
