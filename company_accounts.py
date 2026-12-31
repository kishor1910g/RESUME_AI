"""The company login: register a company, share its code, manage recruiters."""
import re
import secrets
import time

from flask import (abort, current_app, flash, g, redirect, render_template,
                   request, url_for)

import companies
import company_facts
import services
from database import get_db, log_activity
from job_form import JOB_FIELDS, validate_job
from screening import ranked

LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0/O or 1/I mix-ups
SECTORS = sorted({row[1] for row in companies.COMPANIES}
                 | {row[1] for row in companies.MORE_COMPANIES}) + ["Other"]


def clean_code(text):
    return re.sub(r"[^A-Z0-9]", "", (text or "").upper())


def shown(code):
    """ABCD-EFGH is easier to read out than ABCDEFGH."""
    return f"{code[:4]}-{code[4:]}" if code else ""


def new_code(db, company_id):
    while True:
        code = "".join(secrets.choice(LETTERS) for _ in range(8))
        if not db.execute("SELECT 1 FROM companies WHERE join_code = ?",
                          (code,)).fetchone():
            break
    db.execute("UPDATE companies SET join_code = ? WHERE id = ?",
               (code, company_id))
    return code


def company_for_code(db, text):
    code = clean_code(text)
    if not code:
        return None
    return db.execute("SELECT * FROM companies WHERE join_code = ?",
                      (code,)).fetchone()


def unclaimed(db):
    """Listed companies that nobody has registered yet."""
    return db.execute(
        """SELECT * FROM companies WHERE id NOT IN
               (SELECT company_id FROM users WHERE role = 'company')
           ORDER BY name""").fetchall()


def choose_company(db, form, errors):
    """Return a company id for a new company account, or None with errors."""
    if form.get("company_id") != "new":
        company_id = form.get("company_id", type=int)
        if company_id not in [row["id"] for row in unclaimed(db)]:
            errors.append("Choose your company. A company can be registered "
                          "only once.")
            return None
        return company_id
    name = " ".join(form.get("company_name", "").split())
    city = " ".join(form.get("city", "").split())
    sector = form.get("sector", "")
    taken = {row["name"].lower() for row in
             db.execute("SELECT name FROM companies")}
    taken |= {old.lower() for old in companies._FIRST_VERSION}
    if not 2 <= len(name) <= 60:
        errors.append("Enter the company name.")
    elif name.lower() in taken:
        errors.append("That company is already listed. Pick it from the list.")
    if not 2 <= len(city) <= 40:
        errors.append("Enter the city.")
    if sector not in SECTORS:
        errors.append("Choose an industry.")
    return None if errors else ("new", name, sector, city)


def register(app, get_job_or_404):
    app.jinja_env.filters["code"] = shown

    @app.route("/company")
    def team():
        db = get_db()
        company = db.execute("SELECT * FROM companies WHERE id = ?",
                             (g.user["company_id"],)).fetchone()
        people = db.execute(
            """SELECT id, name, email, created_at FROM users
               WHERE role = 'recruiter' AND company_id = ? AND approved = 1
               ORDER BY name""", (company["id"],)).fetchall()
        waiting = db.execute(
            """SELECT id, name, email, created_at FROM users
               WHERE role = 'recruiter' AND company_id = ? AND approved = 0
               ORDER BY created_at""", (company["id"],)).fetchall()
        jobs = vacancy_list(db, company["id"])
        open_jobs = [j for j in jobs if not j["closed"]]
        return render_template(
            "team.html", company=company, people=people, waiting=waiting,
            jobs=open_jobs,
            positions=sum(j["positions"] for j in open_jobs),
            applications=sum(j["applicants"] for j in jobs),
            most=max([j["applicants"] for j in open_jobs] + [1]))

    def vacancy_list(db, company_id):
        return db.execute(
            """SELECT j.*, (SELECT COUNT(*) FROM applications a
                            WHERE a.job_id = j.id) AS applicants
               FROM jobs j WHERE j.company_id = ?
               ORDER BY j.closed, j.id DESC""", (company_id,)).fetchall()

    def read_positions(errors):
        positions = request.form.get("positions", type=int)
        if positions is None or not 1 <= positions <= 999:
            errors.append("Number of positions must be from 1 to 999.")
            return request.form.get("positions", "")
        return positions

    def save_vacancy(job_id=None):
        """Create or update a vacancy.  Returns (data, errors)."""
        data, errors = validate_job(request.form)
        data["positions"] = read_positions(errors)
        if errors:
            return data, errors
        db = get_db()
        names = list(JOB_FIELDS) + ["positions"]
        values = [data[name] for name in names]
        if job_id is None:
            db.execute(
                f"INSERT INTO jobs (company_id, {', '.join(names)}) "
                f"VALUES (?, {', '.join('?' * len(names))})",
                [g.user["company_id"]] + values)
        else:
            db.execute(
                f"UPDATE jobs SET {', '.join(n + ' = ?' for n in names)}, "
                "updated_at = datetime('now', 'localtime') WHERE id = ?",
                values + [job_id])
            services.rescore_job(db, get_job_or_404(job_id),
                                 current_app.config["MATCHER"])
        log_activity(db, f"Vacancy saved: {data['title']}",
                     g.user["company_id"])
        db.commit()
        flash("Vacancy saved.", "success")
        return data, errors

    @app.route("/company/vacancies", methods=["GET", "POST"])
    def vacancies():
        data, errors = {"positions": 1}, []
        if request.method == "POST":
            data, errors = save_vacancy()
            if not errors:
                return redirect(url_for("vacancies"))
        return render_template(
            "vacancies.html", job=data, errors=errors, editing=False,
            jobs=vacancy_list(get_db(), g.user["company_id"]))

    @app.route("/company/vacancies/<int:job_id>", methods=["GET", "POST"])
    def edit_vacancy(job_id):
        data, errors = dict(get_job_or_404(job_id)), []
        if request.method == "POST":
            data, errors = save_vacancy(job_id)
            if not errors:
                return redirect(url_for("vacancies"))
        return render_template("vacancies.html", job=data, errors=errors,
                               editing=True, jobs=[])

    @app.route("/company/vacancies/<int:job_id>/close", methods=["POST"])
    def close_vacancy(job_id):
        db = get_db()
        closed = 0 if get_job_or_404(job_id)["closed"] else 1
        db.execute("UPDATE jobs SET closed = ? WHERE id = ?", (closed, job_id))
        db.commit()
        flash("Vacancy closed." if closed else "Vacancy opened again.",
              "success")
        return redirect(url_for("vacancies"))

    @app.route("/company/jobs/<int:job_id>")
    def company_applicants(job_id):
        rows = [row for row in ranked(job_id) if row["applied"]]
        return render_template("applicants.html", job=get_job_or_404(job_id),
                               rows=rows)

    @app.route("/company/profile", methods=["GET", "POST"])
    def company_profile():
        """What officials want applicants to know about their company."""
        db = get_db()
        limits = {"description": 600, "founded": 4, "employees": 40,
                  "growth": 1500, "website": 120, "locations": 300,
                  "hiring": 800}
        errors = []
        if request.method == "POST":
            data = {name: request.form.get(name, "").strip()
                    for name in limits}
            for name, limit in limits.items():
                if len(data[name]) > limit:
                    errors.append(f"{name.capitalize()}: at most {limit} "
                                  "characters.")
            if data["founded"] and not re.fullmatch(r"(18|19|20)\d\d",
                                                    data["founded"]):
                errors.append("Founded must be a year, such as 2005.")
            if data["website"]:
                if "://" not in data["website"]:
                    data["website"] = "https://" + data["website"]
                if not re.fullmatch(r"https?://[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+"
                                    r"(/[^\s<>\"']*)?", data["website"]):
                    errors.append("Website must look like www.example.com.")
            if not errors:
                db.execute(
                    f"UPDATE companies SET "
                    f"{', '.join(name + ' = ?' for name in limits)} "
                    "WHERE id = ?",
                    [data[n] for n in limits] + [g.user["company_id"]])
                log_activity(db, "Company profile updated",
                             g.user["company_id"])
                db.commit()
                flash("Company profile saved. Applicants can see it now.",
                      "success")
                return redirect(url_for("company_profile"))
        else:
            data = db.execute("SELECT * FROM companies WHERE id = ?",
                              (g.user["company_id"],)).fetchone()
        return render_template("company_profile.html", data=data,
                               known=company_facts.FACTS.get(
                                   g.user["company"], {}),
                               errors=errors)

    @app.route("/company/new-code", methods=["POST"])
    def change_code():
        db = get_db()
        new_code(db, g.user["company_id"])
        log_activity(db, "The company code was changed.", g.user["company_id"])
        db.commit()
        flash("New code ready. The old code no longer works.", "success")
        return redirect(url_for("team"))

    @app.route("/company/recruiters/<int:user_id>/approve", methods=["POST"])
    def approve_recruiter(user_id):
        db = get_db()
        done = db.execute(
            """UPDATE users SET approved = 1 WHERE id = ? AND role = 'recruiter'
               AND company_id = ? AND approved = 0""",
            (user_id, g.user["company_id"]))
        if not done.rowcount:
            abort(404)
        log_activity(db, "A recruiter was approved.", g.user["company_id"])
        db.commit()
        flash("Recruiter approved. They can sign in and work now.", "success")
        return redirect(url_for("team"))

    @app.route("/company/recruiters/<int:user_id>/remove", methods=["POST"])
    def remove_recruiter(user_id):
        db = get_db()
        done = db.execute(
            """DELETE FROM users WHERE id = ? AND role = 'recruiter'
               AND company_id = ?""", (user_id, g.user["company_id"]))
        if not done.rowcount:
            abort(404)
        db.commit()
        flash("Recruiter removed. Change the code too, so they cannot "
              "register again.", "success")
        return redirect(url_for("team"))
