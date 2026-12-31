"""Accounts, access rules, the applicant pages and the company job portal."""
import io
import re
import secrets
import sqlite3
import time

from flask import (abort, current_app, flash, g, redirect, render_template,
                   request, session, url_for)
from werkzeug.datastructures import FileStorage
from werkzeug.security import check_password_hash, generate_password_hash

import company_accounts
import company_facts
import company_info
import json

import learning
import resume_builder
import sample_data
import services
from ai_engine.ranking_engine import evaluate, match_skills
from ai_engine.resume_parser import EMAIL, scoring_text
from database import get_db, log_activity
from insights import breakdown, resume_tips

# Who may open what.  Anything not listed here is for recruiters only, and
# a recruiter can open only their own company's jobs and candidates.
COMPANY = {"team", "change_code", "remove_recruiter", "approve_recruiter",
           "vacancies",
           "edit_vacancy", "close_vacancy", "company_applicants",
           "company_profile"}
# A company may also read these, but only for people who applied to it.
COMPANY_READS = {"candidate", "resume_file", "resume_page"}
PUBLIC = {"static", "dashboard", "login", "register", "demo_login",
          "how_it_works"}
SIGNED_IN = {"logout"}
APPLICANT = {"build_resume", "me", "my_resume", "remove_resume", "consent", "companies",
             "company", "apply", "withdraw", "interest", "inbox", "thread", "resume_check",
             "reply"}


# Ready-made accounts for showing the project.  They work only on the
# computer that runs the app, so the known password is no use to others.
DEMO_EMAILS = {role: f"demo.{role}@example.com"
               for role in ("applicant", "recruiter", "company")}
DEMO_PASSWORD = "demo1234"
DEMO_CODE = "DEMO2026"
# One company from each of several fields, for showing different rankings.
DEMO_COMPANIES = ["Zoho", "Apollo Hospitals", "HDFC Bank", "Ashok Leyland",
                  "Siemens", "Flipkart"]
EVERYDAY_SKILLS = {"Communication", "Teamwork", "Excel", "Leadership",
                   "Customer Service"}
DEMO_APPLICANT = "Kishore G"
# Company officials need this to register a company (local demo only; set
# RESUME_AI_SITE_CODE to choose another).
DEMO_OFFICIAL_CODE = "ADMIN-2026"


def is_this_computer():
    return request.remote_addr in ("127.0.0.1", "::1")


def sign_in(user_id):
    session.clear()
    session["user_id"] = user_id


def add_user(db, email, name, password, role, company_id=None, consent=0,
             approved=1):
    return db.execute(
        """INSERT INTO users (email, name, password_hash, role, company_id,
               consent, approved) VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (email, name, generate_password_hash(password), role, company_id,
         consent, approved)).lastrowid


def too_many(log, key, limit, seconds):
    """True when `key` has done this `limit` times in the last `seconds`.
    Otherwise it counts this try.  `log` is a dict kept in memory."""
    now = time.monotonic()
    recent = [t for t in log.get(key, []) if now - t < seconds]
    if len(recent) >= limit:
        log[key] = recent
        return True
    log[key] = recent + [now]
    return False


def set_resume(db, user, resume):
    """Link a new resume and move the user's applications over to it."""
    old = user["resume_id"]
    folder = current_app.config["UPLOAD_FOLDER"]
    matcher = current_app.config["MATCHER"]
    if resume["candidate_name"] is None:
        db.execute("UPDATE resumes SET candidate_name = ? WHERE id = ?",
                   (user["name"], resume["id"]))
        resume = db.execute("SELECT * FROM resumes WHERE id = ?",
                            (resume["id"],)).fetchone()
    db.execute("UPDATE users SET resume_id = ? WHERE id = ?",
               (resume["id"], user["id"]))
    applied = db.execute(
        "SELECT j.* FROM applications a JOIN jobs j ON j.id = a.job_id "
        "WHERE a.user_id = ?", (user["id"],)).fetchall()
    if old and old != resume["id"]:
        for job in applied:  # keeps the recruiter's status and notes
            db.execute("UPDATE OR REPLACE evaluations SET resume_id = ? "
                       "WHERE resume_id = ? AND job_id = ?",
                       (resume["id"], old, job["id"]))
        db.execute("DELETE FROM evaluations WHERE resume_id = ? "
                   "AND source = 'pool'", (old,))
        services.remove_orphans(db, folder)
    for job in applied:
        services.score_resume(db, job, resume, matcher)


def demo_resume(db, user_id):
    """Give the demo applicant a made-up resume."""
    data = sample_data.resume_data(
        DEMO_APPLICANT, "B.Tech Computer Science, 2025",
        "Python, SQL, Git, HTML, CSS, JavaScript",
        "Software Intern, Example Works, Jan 2025 - Jun 2025\n"
        "Wrote small Python tools and SQL reports.",
        "Chat App: built in Python.", "Won a college hackathon.")
    upload = FileStorage(
        io.BytesIO(resume_builder.make_pdf(data, sample_data.NOTE)),
        filename=DEMO_APPLICANT.replace(" ", "_") + ".pdf")
    resume, error = services.store_resume(
        db, upload, current_app.config["UPLOAD_FOLDER"])
    if not error:
        user = db.execute("SELECT * FROM users WHERE id = ?",
                          (user_id,)).fetchone()
        set_resume(db, user, resume)


def demo_account(db, role, company_id=None):
    """Create (once) the ready-made demo account for a role, and move it to
    another demo company when one is chosen."""
    email = DEMO_EMAILS[role]
    user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if user is None:
        name = {"applicant": DEMO_APPLICANT, "recruiter": "Demo Recruiter",
                "company": "Demo Company"}[role]
        user_id = add_user(db, email, name, DEMO_PASSWORD, role,
                           None if role == "applicant" else 1,
                           1 if role == "applicant" else 0)
        if role == "applicant":
            demo_resume(db, user_id)
    else:
        user_id = user["id"]
        # Accounts made by an earlier version get today's demo names.
        if role == "recruiter" and user["name"] != "Demo Recruiter":
            db.execute("UPDATE users SET name = 'Demo Recruiter' WHERE id = ?",
                       (user_id,))
        if role == "applicant":
            db.execute("UPDATE users SET name = ? WHERE id = ?",
                       (DEMO_APPLICANT, user_id))
            # The plain demo resume of an earlier version gets the new design.
            # A resume that someone uploaded or built here is left alone.
            if user["name"] != DEMO_APPLICANT or db.execute(
                    "SELECT 1 FROM resumes WHERE id = ? AND original_name = ?",
                    (user["resume_id"],
                     DEMO_APPLICANT.replace(" ", "_") + ".docx")).fetchone():
                demo_resume(db, user_id)
        if not check_password_hash(user["password_hash"], DEMO_PASSWORD):
            db.execute("UPDATE users SET password_hash = ? WHERE id = ?",
                       (generate_password_hash(DEMO_PASSWORD), user_id))
    if company_id and role != "applicant":
        db.execute("UPDATE users SET company_id = ? WHERE id = ?",
                   (company_id, user_id))
        if role == "company" and company_id != 1 and not db.execute(
                "SELECT join_code FROM companies WHERE id = ?",
                (company_id,)).fetchone()[0]:
            company_accounts.new_code(db, company_id)
    if role != "applicant":  # give the first demo company its easy code
        db.execute(
            """UPDATE companies SET join_code = ? WHERE id = 1
               AND join_code IS NULL AND NOT EXISTS (SELECT 1 FROM users
                   WHERE role = 'company' AND company_id = 1 AND email != ?)""",
            (DEMO_CODE, DEMO_EMAILS["company"]))
    db.commit()
    return user_id


def sign_in_page():
    """The front page: one tab for each kind of account."""
    role = request.values.get("role")
    if role not in DEMO_EMAILS:
        role = "applicant"
    demo = None
    if is_this_computer():
        demo = {"email": DEMO_EMAILS[role], "password": DEMO_PASSWORD,
                "code": None, "official": None, "companies": []}
        db = get_db()
        taken = db.execute(
            """SELECT 1 FROM users WHERE role = 'company' AND company_id = 1
               AND email != ?""", (DEMO_EMAILS["company"],)).fetchone()
        if role == "recruiter" and not taken:
            demo_account(db, "company")  # so the demo code is ready to use
            demo["code"] = db.execute(
                "SELECT join_code FROM companies WHERE id = 1").fetchone()[0]
        if role == "company" and not current_app.config["SITE_CODE"]:
            demo["official"] = DEMO_OFFICIAL_CODE
        if role != "applicant":
            demo["companies"] = demo_companies(db)
    return render_template("login.html", role=role, demo=demo)


def demo_companies(db):
    """The companies a demo recruiter or demo company can switch between."""
    marks = ", ".join("?" * len(DEMO_COMPANIES))
    rows = db.execute(f"SELECT id, name, sector FROM companies WHERE name IN ({marks})",
                      DEMO_COMPANIES).fetchall()
    return sorted(rows, key=lambda row: DEMO_COMPANIES.index(row["name"]))


def demo_applicants(db, company_id):
    """Give a demo company some made-up people who have applied."""
    jobs = db.execute("SELECT * FROM jobs WHERE company_id = ? AND closed = 0 "
                      "ORDER BY id DESC", (company_id,)).fetchall()
    if not jobs:
        return
    filled = db.execute(
        """SELECT 1 FROM applications a JOIN users u ON u.id = a.user_id
           JOIN jobs j ON j.id = a.job_id
           WHERE j.company_id = ? AND u.email LIKE '%@demo.example.com'""",
        (company_id,)).fetchone()
    people = sample_data.PEOPLE + sample_data.MORE_PEOPLE
    for number, person in enumerate(people, 1):
        email = f"applicant{number}@demo.example.com"
        find = """SELECT u.*, r.original_name FROM users u
                  LEFT JOIN resumes r ON r.id = u.resume_id WHERE u.email = ?"""
        user = db.execute(find, (email,)).fetchone()
        stem = person[0].replace(" ", "_") + "_demo"
        # New people get a resume; the plain one of an earlier version is swapped.
        if user is None or user["original_name"] == stem + ".docx":
            upload = FileStorage(
                io.BytesIO(resume_builder.make_pdf(
                    sample_data.resume_data(*person), "Demo application")),
                filename=stem + ".pdf")
            resume, error = services.store_resume(
                db, upload, current_app.config["UPLOAD_FOLDER"])
            if error:
                continue
            if user is None:
                add_user(db, email, person[0], secrets.token_hex(16), "applicant")
                user = db.execute(find, (email,)).fetchone()
            set_resume(db, user, resume)
            user = db.execute(find, (email,)).fetchone()
        if filled or user["resume_id"] is None:
            continue
        resume = db.execute("SELECT * FROM resumes WHERE id = ?",
                            (user["resume_id"],)).fetchone()

        def fit(job):
            required = services.split_job_skills(job)[0]
            matched = match_skills(required, resume["raw_text"])[0]
            if not {m["skill"] for m in matched} - EVERYDAY_SKILLS:
                return 0  # sharing only "Communication" is not a reason to apply
            return len(matched) / len(required)

        # Each person applies to the two vacancies that suit them best.
        for job in sorted(jobs, key=fit, reverse=True)[:2]:
            if fit(job) == 0:
                continue
            db.execute("INSERT OR IGNORE INTO applications (user_id, job_id) "
                       "VALUES (?, ?)", (user["id"], job["id"]))
            services.score_resume(db, job, resume,
                                  current_app.config["MATCHER"])
    db.commit()


def register(app, get_job_or_404):
    company_accounts.register(app, get_job_or_404)
    app.jinja_env.globals["study_plan"] = learning.plan
    app.jinja_env.globals.update(
        about=company_info.ABOUT, initials=company_info.initials,
        badge_colour=company_info.colour,
        demo_choices=lambda: (
            demo_companies(get_db()) if g.get("user") and is_this_computer()
            and g.user["role"] != "applicant"
            and g.user["email"] in DEMO_EMAILS.values() else []),
        logo_file=lambda name: company_info.logo_file(app.static_folder, name))

    @app.before_request
    def check_access():
        user_id = session.get("user_id")
        g.user = get_db().execute(
            """SELECT u.*, c.name AS company FROM users u
               LEFT JOIN companies c ON c.id = u.company_id WHERE u.id = ?""",
            (user_id,)).fetchone() if user_id else None
        endpoint = request.endpoint
        if (g.user is not None and g.user["role"] == "recruiter"
                and not g.user["approved"]
                and endpoint not in ("static", "logout", None)):
            # Waiting for the company to approve this recruiter.
            return render_template("pending.html")
        if endpoint is None or endpoint in PUBLIC:
            return None
        if g.user is None:
            return redirect(url_for("login"))
        if endpoint in SIGNED_IN:
            return None
        args = request.view_args or {}
        if (g.user["role"] == "company" and endpoint in COMPANY_READS
                and request.method == "GET"):
            if not get_db().execute(
                    """SELECT 1 FROM evaluations e
                       JOIN jobs j ON j.id = e.job_id
                       JOIN users u ON u.resume_id = e.resume_id
                       JOIN applications a ON a.user_id = u.id
                            AND a.job_id = e.job_id
                       WHERE e.id = ? AND j.company_id = ?""",
                    (args["evaluation_id"], g.user["company_id"])).fetchone():
                abort(404)
            return None
        wanted = ("applicant" if endpoint in APPLICANT
                  else "company" if endpoint in COMPANY else "recruiter")
        if g.user["role"] != wanted:
            abort(403)
        if wanted == "company" and "job_id" in args:
            job = get_job_or_404(args["job_id"])
            if job["company_id"] != g.user["company_id"]:
                abort(404)
        if wanted == "recruiter":
            job_id = args.get("job_id")
            if "evaluation_id" in args:
                row = get_db().execute(
                    "SELECT job_id FROM evaluations WHERE id = ?",
                    (args["evaluation_id"],)).fetchone()
                if row is None:
                    abort(404)
                job_id = row["job_id"]
            if job_id is not None:
                if get_job_or_404(job_id)["company_id"] != g.user["company_id"]:
                    abort(404)  # do not reveal other companies' records
        return None

    failures = {}  # address -> times of recent wrong passwords
    signups = {}   # address -> times of recent new accounts

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            now = time.monotonic()
            recent = [t for t in failures.get(request.remote_addr, [])
                      if now - t < 60]
            if len(recent) >= 5:
                flash("Too many wrong passwords. Wait one minute.", "danger")
                return sign_in_page()
            email = request.form.get("email", "").strip().lower()
            tab = request.form.get("role")
            demo = next((r for r, e in DEMO_EMAILS.items() if e == email), None)
            if demo and is_this_computer():
                demo_account(get_db(), demo)
            user = get_db().execute(
                "SELECT * FROM users WHERE email = ?", (email,)).fetchone()
            if demo and not is_this_computer():
                user = None
            if user and check_password_hash(user["password_hash"],
                                            request.form.get("password", "")):
                if tab and tab != user["role"]:
                    flash(f"That is a {user['role']} account. Use the "
                          f"{user['role'].capitalize()} tab.", "warning")
                    return sign_in_page()
                failures.pop(request.remote_addr, None)
                if demo and user["company_id"]:
                    demo_applicants(get_db(), user["company_id"])
                sign_in(user["id"])
                return redirect(url_for("dashboard"))
            failures[request.remote_addr] = recent + [now]
            time.sleep(1)  # slows down guessing
            flash("Wrong email or password.", "danger")
        return sign_in_page()

    @app.route("/logout", methods=["POST"])
    def logout():
        session.clear()
        return redirect(url_for("dashboard"))

    @app.route("/register/<any(applicant, recruiter, company):role>",
               methods=["GET", "POST"])
    def register(role):  # noqa: F811
        db = get_db()
        # Only company officials, who are given a code, may register a company.
        site_code = current_app.config["SITE_CODE"] or (
            DEMO_OFFICIAL_CODE if is_this_computer() else "")
        need_code = role == "company"
        errors, form = [], request.form
        if request.method == "POST" and too_many(
                signups, request.remote_addr,
                current_app.config.get("SIGNUP_LIMIT", 10), 3600):
            errors.append("Too many new accounts from this address. "
                          "Try again in an hour.")
            return render_template(
                "register.html", role=role, errors=errors, need_code=need_code,
                companies=(company_accounts.unclaimed(db)
                           if role == "company" else []),
                sectors=company_accounts.SECTORS), 429
        if request.method == "POST":
            name = " ".join(form.get("name", "").split())
            email = form.get("email", "").strip().lower()
            password = form.get("password", "")
            company_id = None
            if not 2 <= len(name) <= 80:
                errors.append("Enter your name.")
            if not EMAIL.fullmatch(email) or len(email) > 120:
                errors.append("Enter a valid email address.")
            if not 8 <= len(password) <= 128:
                errors.append("The password needs at least 8 characters.")
            if role == "recruiter":
                now = time.monotonic()
                recent = [t for t in failures.get(request.remote_addr, [])
                          if now - t < 60]
                found = (company_accounts.company_for_code(
                    db, form.get("company_code")) if len(recent) < 5 else None)
                if len(recent) >= 5:
                    errors.append("Too many wrong codes. Wait one minute.")
                elif found is None or (found["join_code"] == DEMO_CODE
                                       and not is_this_computer()):
                    failures[request.remote_addr] = recent + [now]
                    time.sleep(1)
                    errors.append("The company code is wrong. Ask your "
                                  "company account for it.")
                else:
                    company_id = found["id"]
            elif role == "company":
                if need_code and not (site_code and secrets.compare_digest(
                        form.get("code", "").encode(), site_code.encode())):
                    time.sleep(1)
                    errors.append("The official code is wrong.")
                else:
                    company_id = company_accounts.choose_company(db, form, errors)
            if not errors:
                try:
                    if isinstance(company_id, tuple):  # a company not yet listed
                        company_id = db.execute(
                            "INSERT INTO companies (name, sector, city) "
                            "VALUES (?, ?, ?)", company_id[1:]).lastrowid
                    user_id = add_user(
                        db, email, name, password, role, company_id,
                        1 if role == "applicant" and form.get("consent") else 0,
                        approved=0 if role == "recruiter" else 1)
                    if role == "company":
                        company_accounts.new_code(db, company_id)
                except sqlite3.IntegrityError:
                    db.rollback()
                    errors.append("That email is already registered. Sign in.")
                else:
                    if role == "recruiter":
                        log_activity(db, f"{name} asked to join as a recruiter",
                                     company_id)
                    db.commit()
                    sign_in(user_id)
                    return redirect(url_for("dashboard"))
        return render_template(
            "register.html", role=role, errors=errors, need_code=need_code,
            companies=company_accounts.unclaimed(db) if role == "company" else [],
            sectors=company_accounts.SECTORS)

    @app.route("/demo-login/<any(applicant, recruiter, company):role>", methods=["POST"])
    def demo_login(role):
        """Password-free demo accounts, only on the computer running the app."""
        if not is_this_computer():
            abort(403)
        db = get_db()
        wanted = request.form.get("company_id", type=int)
        if wanted not in [c["id"] for c in demo_companies(db)]:
            wanted = None  # stay with the company chosen last time
        user_id = demo_account(db, role, wanted)
        if role != "applicant":
            demo_applicants(db, db.execute(
                "SELECT company_id FROM users WHERE id = ?", (user_id,)).fetchone()[0])
        sign_in(user_id)
        return redirect(url_for("dashboard"))

    # ---- Applicant ----
    @app.route("/me")
    def me():
        db = get_db()
        resume = db.execute("SELECT * FROM resumes WHERE id = ?",
                            (g.user["resume_id"],)).fetchone()
        applications = db.execute(
            """SELECT a.id, a.created_at, j.title, c.id AS company_id,
                      c.name AS company, e.review_status
               FROM applications a JOIN jobs j ON j.id = a.job_id
               JOIN companies c ON c.id = j.company_id
               LEFT JOIN evaluations e ON e.job_id = a.job_id
                    AND e.resume_id = ?
               WHERE a.user_id = ? ORDER BY a.id DESC""",
            (g.user["resume_id"], g.user["id"])).fetchall()
        interests = db.execute(
            """SELECT c.* FROM interests i JOIN companies c ON c.id = i.company_id
               WHERE i.user_id = ? ORDER BY c.name""", (g.user["id"],)).fetchall()
        gaps = {}  # missing skill -> job titles that ask for it
        if resume:
            text = scoring_text(resume["raw_text"], g.user["name"])
            for job in db.execute(
                    "SELECT j.* FROM applications a JOIN jobs j "
                    "ON j.id = a.job_id WHERE a.user_id = ?", (g.user["id"],)):
                for skill in match_skills(
                        services.split_job_skills(job)[0], text)[1]:
                    gaps.setdefault(skill, set()).add(job["title"])
        return render_template("me.html", resume=resume,
                               gaps=sorted(gaps.items(),
                                           key=lambda g: -len(g[1])),
                               applications=applications, interests=interests)

    @app.route("/me/build", methods=["GET", "POST"])
    def build_resume():
        """Side feature: make a resume from a form, download it or save it."""
        db = get_db()
        errors, data = [], None
        if request.method == "POST":
            row = db.execute("SELECT data_json FROM resume_drafts WHERE user_id = ?",
                             (g.user["id"],)).fetchone()
            saved = json.loads(row[0]).get("photo", "") if row else ""
            data, errors = resume_builder.read_form(
                request.form, request.files.get("photo"), saved)
            db.execute("INSERT OR REPLACE INTO resume_drafts VALUES (?, ?)",
                       (g.user["id"], json.dumps(data)))
            db.commit()
            action = request.form.get("action")
            if not errors:
                stem = re.sub(r"[^A-Za-z0-9]+", "_", data["name"]).strip("_") or "Resume"
                if action in ("pdf", "preview"):
                    body, kind, ext = resume_builder.make_pdf(data), "application/pdf", "pdf"
                elif action == "docx":
                    body, ext = resume_builder.make_docx(data), "docx"
                    kind = ("application/vnd.openxmlformats-officedocument."
                            "wordprocessingml.document")
                elif action == "portal":
                    upload = FileStorage(io.BytesIO(resume_builder.make_pdf(data)),
                                         filename=f"{stem}_Resume.pdf")
                    resume, error = services.store_resume(
                        db, upload, current_app.config["UPLOAD_FOLDER"])
                    if error:
                        errors.append(error)
                    else:
                        set_resume(db, g.user, resume)
                        db.commit()
                        flash("Your built resume is saved to your profile.", "success")
                        return redirect(url_for("me"))
                else:
                    body = None
                    flash("Draft saved.", "success")
                if body is not None:
                    response = current_app.response_class(body, mimetype=kind)
                    where = "inline" if action == "preview" else "attachment"
                    response.headers["Content-Disposition"] = (
                        f'{where}; filename="{stem}_Resume.{ext}"')
                    response.headers["Cache-Control"] = "private, no-store"
                    return response
        else:
            row = db.execute("SELECT data_json FROM resume_drafts WHERE user_id = ?",
                             (g.user["id"],)).fetchone()
            data = json.loads(row[0]) if row else None
        if request.method == "GET" and request.args.get("demo"):
            data = resume_builder.DEMO  # shown only; saved when the user saves
        if data is None:
            data = {"name": g.user["name"], "email": g.user["email"]}
        data = resume_builder.complete(data)
        return render_template("build_resume.html", d=data, errors=errors,
                               rows=range(resume_builder.ROWS),
                               designs=resume_builder.DESIGNS)

    @app.route("/me/resume", methods=["POST"])
    def my_resume():
        db = get_db()
        file = request.files.get("resume")
        if file is None or not file.filename:
            flash("Choose a PDF or DOCX file.", "warning")
            return redirect(url_for("me"))
        resume, error = services.store_resume(
            db, file, current_app.config["UPLOAD_FOLDER"])
        if error:
            flash(error, "danger")
        else:
            set_resume(db, g.user, resume)
            db.commit()
            flash("Your resume was saved.", "success")
        return redirect(url_for("me"))

    @app.route("/me/resume/remove", methods=["POST"])
    def remove_resume():
        db = get_db()
        old = g.user["resume_id"]
        db.execute("DELETE FROM evaluations WHERE resume_id = ?", (old,))
        db.execute("DELETE FROM applications WHERE user_id = ?", (g.user["id"],))
        db.execute("UPDATE users SET resume_id = NULL WHERE id = ?",
                   (g.user["id"],))
        services.remove_orphans(db, current_app.config["UPLOAD_FOLDER"])
        db.commit()
        flash("Your resume and applications were removed.", "success")
        return redirect(url_for("me"))

    @app.route("/me/consent", methods=["POST"])
    def consent():
        db = get_db()
        agreed = 1 if request.form.get("consent") else 0
        db.execute("UPDATE users SET consent = ? WHERE id = ?",
                   (agreed, g.user["id"]))
        if not agreed and g.user["resume_id"]:
            db.execute("DELETE FROM evaluations WHERE resume_id = ? "
                       "AND source = 'pool'", (g.user["resume_id"],))
        db.commit()
        flash("Your sharing choice was saved.", "success")
        return redirect(url_for("me"))

    # ---- Job portal ----
    @app.route("/companies")
    def companies():
        rows = get_db().execute(
            """SELECT c.*, COUNT(j.id) AS openings,
                      GROUP_CONCAT(j.title || ' ' || j.required_skills, ' ') AS words,
                      GROUP_CONCAT(j.title, ', ') AS roles,
                      (SELECT COUNT(*) FROM interests i
                       WHERE i.company_id = c.id) AS interested,
                      EXISTS (SELECT 1 FROM interests i WHERE i.company_id = c.id
                              AND i.user_id = ?) AS mine
               FROM companies c LEFT JOIN jobs j ON j.company_id = c.id
                    AND j.closed = 0
               GROUP BY c.id ORDER BY mine DESC, interested DESC, c.name""",
            (g.user["id"],)).fetchall()
        industries = sorted({r["sector"] for r in rows})
        top = get_db().execute(
            """SELECT c.*, SUM(j.positions) AS positions, COUNT(j.id) AS roles
               FROM companies c JOIN jobs j ON j.company_id = c.id
               WHERE j.closed = 0 GROUP BY c.id
               ORDER BY positions DESC, roles DESC, c.name LIMIT 6""").fetchall()
        return render_template("companies.html", companies=rows, top=top,
                               industries=industries)

    @app.route("/companies/<int:company_id>")
    def company(company_id):
        db = get_db()
        row = db.execute("SELECT * FROM companies WHERE id = ?",
                         (company_id,)).fetchone()
        if row is None:
            abort(404)
        resume = db.execute("SELECT * FROM resumes WHERE id = ?",
                            (g.user["resume_id"],)).fetchone()
        text = (scoring_text(resume["raw_text"], g.user["name"])
                if resume else "")
        applied = {r["job_id"] for r in db.execute(
            "SELECT job_id FROM applications WHERE user_id = ?",
            (g.user["id"],))}
        jobs = []
        for job in db.execute("SELECT * FROM jobs WHERE company_id = ? "
                              "AND closed = 0 ORDER BY id DESC", (company_id,)):
            required = services.split_job_skills(job)[0]
            found, missing = match_skills(required, text)
            jobs.append((job, [f["skill"] for f in found], missing))
        interested = db.execute(
            "SELECT 1 FROM interests WHERE user_id = ? AND company_id = ?",
            (g.user["id"], company_id)).fetchone() is not None
        asked = sorted({s for job, _, _ in jobs
                        for s in services.split_job_skills(job)[0]})
        details, general = company_facts.for_page(row)
        return render_template("company.html", company=row, jobs=jobs,
                               details=details, general=general,
                               asked=asked,
                               positions=sum(j["positions"] for j, _, _ in jobs),
                               interested=interested,
                               applied=applied, has_resume=bool(resume))

    @app.route("/companies/<int:company_id>/interest", methods=["POST"])
    def interest(company_id):
        db = get_db()
        if not db.execute("SELECT 1 FROM companies WHERE id = ?",
                          (company_id,)).fetchone():
            abort(404)
        removed = db.execute(
            "DELETE FROM interests WHERE user_id = ? AND company_id = ?",
            (g.user["id"], company_id)).rowcount
        if not removed:
            db.execute("INSERT INTO interests (user_id, company_id) VALUES (?, ?)",
                       (g.user["id"], company_id))
        db.commit()
        return redirect(url_for("company", company_id=company_id))

    @app.route("/check/<int:job_id>")
    def resume_check(job_id):
        """The applicant's own match for a job.  Nothing is saved or sent."""
        job = get_job_or_404(job_id)
        db = get_db()
        resume = db.execute("SELECT * FROM resumes WHERE id = ?",
                            (g.user["resume_id"],)).fetchone()
        if resume is None:
            flash("Add your resume first.", "warning")
            return redirect(url_for("me"))
        if job["closed"]:
            abort(404)
        skill, meaning, overall, details = evaluate(
            job, *services.split_job_skills(job), resume["raw_text"],
            resume["candidate_name"], current_app.config["MATCHER"])
        item = {"skill_score": skill, "semantic_score": meaning,
                "overall_score": overall, "details": details}
        return render_template(
            "check.html", job=job, c=item, d=details,
            why=breakdown(job, item), tips=resume_tips(job, item),
            company=db.execute("SELECT * FROM companies WHERE id = ?",
                               (job["company_id"],)).fetchone(),
            applied=db.execute(
                "SELECT 1 FROM applications WHERE user_id = ? AND job_id = ?",
                (g.user["id"], job_id)).fetchone())

    @app.route("/apply/<int:job_id>", methods=["POST"])
    def apply(job_id):
        db = get_db()
        job = get_job_or_404(job_id)
        if job["closed"]:
            flash("That vacancy is closed.", "warning")
            return redirect(url_for("company", company_id=job["company_id"]))
        resume = db.execute("SELECT * FROM resumes WHERE id = ?",
                            (g.user["resume_id"],)).fetchone()
        if resume is None:
            flash("Add your resume first.", "warning")
            return redirect(url_for("me"))
        limit = current_app.config.get("APPLY_LIMIT", 10)
        recent = db.execute(
            "SELECT COUNT(*) FROM applications WHERE user_id = ? AND "
            "created_at >= datetime('now', 'localtime', '-1 hour')",
            (g.user["id"],)).fetchone()[0]
        if recent >= limit:
            flash(f"You can send {limit} applications in one hour. "
                  "Please try again later.", "warning")
            return redirect(url_for("company", company_id=job["company_id"]))
        db.execute("INSERT OR IGNORE INTO applications (user_id, job_id) "
                   "VALUES (?, ?)", (g.user["id"], job_id))
        services.score_resume(db, job, resume, current_app.config["MATCHER"])
        log_activity(db, f"New application for {job['title']}",
                     job["company_id"])
        db.commit()
        flash("Application sent.", "success")
        return redirect(url_for("me"))

    @app.route("/applications/<int:application_id>/withdraw", methods=["POST"])
    def withdraw(application_id):
        db = get_db()
        row = db.execute(
            "SELECT * FROM applications WHERE id = ? AND user_id = ?",
            (application_id, g.user["id"])).fetchone()
        if row is None:
            abort(404)
        db.execute("DELETE FROM applications WHERE id = ?", (application_id,))
        db.execute("DELETE FROM evaluations WHERE job_id = ? AND resume_id = ?",
                   (row["job_id"], g.user["resume_id"]))
        db.commit()
        flash("Application withdrawn.", "success")
        return redirect(url_for("me"))
