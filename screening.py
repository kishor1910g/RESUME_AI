"""Pages for upload, ranking, candidates, comparison, fairness and reports."""
import csv
import io
import json
import os

from flask import (abort, current_app, flash, jsonify, redirect,
                   render_template, request, send_file, session, url_for, g)

import pymupdf

import inbox
import services
from ai_engine.achievements import label
from ai_engine.explainable_ai import explain
from ai_engine.fairness import review
from ai_engine.interview_generator import questions
from ai_engine.ranking_engine import GROUPS, group_for
from ai_engine.resume_parser import scoring_text
from ai_engine.semantic_matcher import BACKUP
from database import get_db, log_activity
from insights import agreement, breakdown, rank_reasons, verdict
from reports.pdf_generator import ranking_report

STATUSES = ("New", "Shortlisted", "On hold", "Not progressing")


def display_name(row):
    if session.get("blind"):
        return f"Candidate #{row['id']}"
    return row["candidate_name"] or row["original_name"]


def ranked(job_id):
    rows = get_db().execute(
        """SELECT e.*, r.original_name, r.phone,
                  COALESCE((SELECT name FROM users WHERE resume_id = r.id
                            LIMIT 1), r.candidate_name) AS candidate_name,
                  COALESCE((SELECT email FROM users WHERE resume_id = r.id
                            LIMIT 1), r.email) AS email,
                  EXISTS (SELECT 1 FROM users WHERE resume_id = r.id) AS registered,
                  EXISTS (SELECT 1 FROM applications a JOIN users u
                          ON u.id = a.user_id WHERE u.resume_id = r.id
                          AND a.job_id = e.job_id) AS applied
           FROM evaluations e JOIN resumes r ON r.id = e.resume_id
           WHERE e.job_id = ?
           ORDER BY e.source = 'pool', e.overall_score DESC,
                    e.skill_score DESC, e.id""",
        (job_id,)).fetchall()
    result = []
    for position, row in enumerate(rows, 1):
        item = dict(row)
        item["details"] = json.loads(row["details_json"])
        item["rank"] = position
        item["name"] = display_name(item)
        item["group"] = group_for(item["overall_score"], item["skill_score"])
        result.append(item)
    return result


def csv_safe(value):
    """Stop spreadsheet programs treating text as a formula."""
    text = str(value if value is not None else "")
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def register(app, get_job_or_404):
    def get_candidate(evaluation_id):
        row = get_db().execute("SELECT job_id FROM evaluations WHERE id = ?",
                               (evaluation_id,)).fetchone()
        if row is None:
            abort(404)
        job = get_job_or_404(row["job_id"])
        item = next(x for x in ranked(job["id"]) if x["id"] == evaluation_id)
        return job, item

    def resume_path(evaluation_id):
        """(path, original name) of the upload.  The access check runs first."""
        row = get_db().execute(
            """SELECT r.stored_name, r.original_name FROM evaluations e
               JOIN resumes r ON r.id = e.resume_id WHERE e.id = ?""",
            (evaluation_id,)).fetchone()
        if row is None or session.get("blind"):
            abort(404)
        path = os.path.abspath(os.path.join(
            current_app.config["UPLOAD_FOLDER"], row["stored_name"]))
        if not os.path.isfile(path):
            abort(404)
        return path, row["original_name"]

    def private(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "private, no-store"
        return response

    @app.route("/candidates/<int:evaluation_id>/resume")
    def resume_file(evaluation_id):
        path, name = resume_path(evaluation_id)
        return private(send_file(
            path, download_name=name,
            as_attachment=not path.lower().endswith(".pdf")))

    @app.route("/candidates/<int:evaluation_id>/resume/page/<int:number>")
    def resume_page(evaluation_id, number):
        """One PDF page as a picture, so it shows in every browser."""
        path, _ = resume_path(evaluation_id)
        if not path.lower().endswith(".pdf"):
            abort(404)
        with pymupdf.open(path) as document:
            if not 1 <= number <= document.page_count:
                abort(404)
            image = document[number - 1].get_pixmap(dpi=110).tobytes("png")
        return private(send_file(io.BytesIO(image), mimetype="image/png"))

    def handle(job, file):
        return services.process_upload(
            get_db(), job, file, current_app.config["UPLOAD_FOLDER"],
            current_app.config["MATCHER"])

    @app.route("/jobs/<int:job_id>/upload", methods=["GET", "POST"])
    def upload(job_id):
        job = get_job_or_404(job_id)
        limit = current_app.config["MAX_FILES_PER_BATCH"]
        results = []
        if request.method == "POST":
            files = [f for f in request.files.getlist("resumes") if f.filename]
            if not files:
                flash("Choose at least one PDF or DOCX file.", "warning")
            elif len(files) > limit:
                flash(f"Upload at most {limit} files at a time.", "danger")
            else:
                results = [handle(job, f) for f in files]
        failed = get_db().execute(
            """SELECT * FROM resumes WHERE status = 'failed' AND company_id = ?
               ORDER BY id DESC LIMIT 100""", (job["company_id"],)).fetchall()
        return render_template("upload.html", job=job, results=results,
                               failed=failed, limit=limit)

    @app.route("/jobs/<int:job_id>/upload-one", methods=["POST"])
    def upload_one(job_id):
        job = get_job_or_404(job_id)
        file = request.files.get("resume")
        if file is None or not file.filename:
            return jsonify(file="", status="error", message="No file."), 400
        return jsonify(handle(job, file))

    @app.route("/jobs/<int:job_id>/results")
    def results(job_id):
        job = get_job_or_404(job_id)
        services.sync_pool(get_db(), job, current_app.config["MATCHER"])
        rows = ranked(job_id)
        rank_reasons(job, rows)
        replied = {r[0] for r in get_db().execute(
            "SELECT evaluation_id FROM notes GROUP BY evaluation_id "
            "HAVING MAX(CASE WHEN sender = 'applicant' THEN id END) = MAX(id)")}
        podium = ([r for r in rows if r["source"] != "pool"] or rows)[:3]
        backup_in_use = current_app.config["MATCHER"].method == BACKUP
        total = len(rows)
        coverage = []
        for skill in services.split_job_skills(job)[0]:
            have = sum(any(f["skill"] == skill for f in r["details"]["required_found"])
                       for r in rows)
            coverage.append((skill, have, round(100 * have / total) if total else 0))
        counts = {key: sum(r["group"] == key for r in rows) for key in GROUPS}
        wanted = [k for k in job["wanted_achievements"].split(",") if k]
        achieved = [(label(k), sum(k in r["details"]["achievements"] for r in rows))
                    for k in (wanted or sorted(
                        {k for r in rows for k in r["details"]["achievements"]}))]
        shown_kinds = sorted({k for r in rows for k in r["details"]["achievements"]})
        return render_template("results.html", replied=replied, podium=podium, backup_in_use=backup_in_use, job=job, rows=rows,
                               coverage=coverage, counts=counts,
                               achieved=achieved, shown_kinds=shown_kinds)

    @app.route("/jobs/<int:job_id>/rescore", methods=["POST"])
    def rescore(job_id):
        job = get_job_or_404(job_id)
        db = get_db()
        count = services.rescore_job(db, job, current_app.config["MATCHER"])
        log_activity(db, f"Re-scored {count} resumes for {job['title']}",
                     job["company_id"])
        db.commit()
        flash(f"Re-scored {count} resumes.", "success")
        return redirect(url_for("results", job_id=job_id))

    inbox.register(app, get_candidate)

    @app.route("/candidates/<int:evaluation_id>", methods=["GET", "POST"])
    def candidate(evaluation_id):
        job, item = get_candidate(evaluation_id)
        if request.method == "POST":
            status = request.form.get("review_status", "New")
            if status not in STATUSES:
                abort(400)
            db = get_db()
            db.execute("UPDATE evaluations SET review_status = ?, notes = ? WHERE id = ?",
                       (status, request.form.get("notes", "").strip()[:2000],
                        evaluation_id))
            note = ""
            if status == "Shortlisted" and item["review_status"] != status:
                note = inbox.send_selected(db, job, item)
            db.commit()
            flash("Your review was saved." + note, "success")
            return redirect(url_for("candidate", evaluation_id=evaluation_id))
        d = item["details"]
        why = breakdown(job, item)
        if g.user["role"] == "company":
            applied = [x["id"] for x in ranked(job["id"]) if x["applied"]]
            item["rank"] = applied.index(item["id"]) + 1
        row = get_db().execute(
            """SELECT stored_name, raw_text, candidate_name FROM resumes
               WHERE id = ?""", (item["resume_id"],)).fetchone()
        is_pdf = row["stored_name"].lower().endswith(".pdf")
        pages = 0
        path = os.path.join(current_app.config["UPLOAD_FOLDER"],
                            row["stored_name"])
        if is_pdf and os.path.isfile(path):
            with pymupdf.open(path) as document:
                pages = min(document.page_count, 5)
        text = row["raw_text"]
        if session.get("blind"):  # no name or contact details
            text = scoring_text(text, item["candidate_name"]
                                or row["candidate_name"])
        return render_template(
            "candidate.html", limit=inbox.MAX_LENGTH,
            can_message=inbox.reachable(get_db(), item) is not None,
            lines=inbox.conversation(get_db(), evaluation_id), why=why, is_pdf=is_pdf, pages=pages, resume_text=text, job=job, c=item, d=d, statuses=STATUSES,
            reasons=explain(job, item["skill_score"], item["semantic_score"],
                            item["overall_score"], d),
            questions=questions(job, d))

    @app.route("/candidates/<int:evaluation_id>/delete", methods=["POST"])
    def delete_candidate(evaluation_id):
        job, item = get_candidate(evaluation_id)
        if item["registered"]:
            flash("A registered applicant cannot be removed. Set the status "
                  "instead.", "warning")
            return redirect(url_for("candidate", evaluation_id=evaluation_id))
        db = get_db()
        db.execute("DELETE FROM evaluations WHERE id = ?", (evaluation_id,))
        services.remove_orphans(db, current_app.config["UPLOAD_FOLDER"])
        log_activity(db, f"Removed a candidate from {job['title']}",
                     job["company_id"])
        db.commit()
        flash("Candidate removed from this job.", "success")
        return redirect(url_for("results", job_id=job["id"]))

    @app.route("/jobs/<int:job_id>/compare")
    def compare(job_id):
        job = get_job_or_404(job_id)
        chosen = set(request.args.getlist("c", type=int))
        rows = [r for r in ranked(job_id) if r["id"] in chosen]
        if not 2 <= len(rows) <= 4:
            flash("Tick 2 to 4 candidates to compare.", "warning")
            return redirect(url_for("results", job_id=job_id))
        required, preferred = services.split_job_skills(job)
        for row in rows:
            d = row["details"]
            row["has"] = {f["skill"] for f in d["required_found"] + d["preferred_found"]}
        return render_template("comparison.html", job=job, rows=rows,
                               verdict=verdict(rows),
                               skills=[(s, "required") for s in required]
                               + [(s, "preferred") for s in preferred])

    @app.route("/jobs/<int:job_id>/accuracy", methods=["GET", "POST"])
    def accuracy(job_id):
        """Compare the app's order with the order people give by hand."""
        job = get_job_or_404(job_id)
        db = get_db()
        rows = ranked(job_id)
        listed = sorted(rows, key=lambda r: r["name"].lower())
        errors, entered, judge = [], {}, ""
        if request.method == "POST":
            judge = " ".join(request.form.get("judge", "").split())
            entered = {r["id"]: request.form.get(f"p{r['id']}", "").strip()
                       for r in rows}
            given = {key: value for key, value in entered.items() if value}
            if not 1 <= len(judge) <= 40:
                errors.append("Enter the name of the person ranking.")
            if len(given) < 3:
                errors.append("Rank at least 3 candidates.")
            elif sorted(given.values()) != sorted(
                    str(n) for n in range(1, len(given) + 1)):
                errors.append(f"Use each number from 1 to {len(given)} once.")
            if not errors:
                db.execute(
                    """DELETE FROM human_ranks WHERE judge = ? AND evaluation_id
                       IN (SELECT id FROM evaluations WHERE job_id = ?)""",
                    (judge, job_id))
                db.executemany(
                    "INSERT INTO human_ranks VALUES (?, ?, ?)",
                    [(key, judge, int(value)) for key, value in given.items()])
                db.commit()
                flash(f"Saved the order given by {judge}.", "success")
                return redirect(url_for("accuracy", job_id=job_id))
        scores = {r["id"]: r["overall_score"] for r in rows}
        orders = {}
        for row in db.execute(
                """SELECT h.* FROM human_ranks h JOIN evaluations e
                   ON e.id = h.evaluation_id WHERE e.job_id = ?""", (job_id,)):
            orders.setdefault(row["judge"], {})[row["evaluation_id"]] = row["position"]
        results = []
        for name, order in sorted(orders.items()):
            keys = [k for k in order if k in scores]
            if not keys:
                continue
            first = min(keys, key=order.get)
            results.append({
                "judge": name, "count": len(keys),
                "value": agreement([order[k] for k in keys],
                                   [scores[k] for k in keys]),
                "top": scores[first] == max(scores[k] for k in keys)})
        values = [r["value"] for r in results if r["value"] is not None]
        average = round(sum(values) / len(values), 2) if values else None
        return render_template(
            "accuracy.html", job=job, rows=listed, errors=errors,
            entered=entered, judge=judge, results=results, average=average)

    @app.route("/jobs/<int:job_id>/fairness")
    def fairness(job_id):
        job = get_job_or_404(job_id)
        rows = ranked(job_id)
        return render_template("fairness.html", job=job, total=len(rows),
                               report=review(job, rows))

    @app.route("/jobs/<int:job_id>/report.pdf")
    def report(job_id):
        job = get_job_or_404(job_id)
        rows = ranked(job_id)
        if not rows:
            flash("Upload resumes before making a report.", "warning")
            return redirect(url_for("results", job_id=job_id))
        pdf = ranking_report(job, rows, review(job, rows))
        return send_file(io.BytesIO(pdf), mimetype="application/pdf",
                         as_attachment=True,
                         download_name=f"ranking_job_{job_id}.pdf")

    @app.route("/jobs/<int:job_id>/results.csv")
    def export_csv(job_id):
        get_job_or_404(job_id)
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(["Rank", "Group", "Candidate", "Email", "Phone", "Overall",
                         "Skill", "Meaning", "Missing required", "Achievements", "Review", "Notes", "Source"])
        blind = session.get("blind")
        for r in ranked(job_id):
            writer.writerow([csv_safe(v) for v in (
                r["rank"], GROUPS[r["group"]], r["name"], "" if blind else r["email"],
                "" if blind else r["phone"], r["overall_score"],
                r["skill_score"], r["semantic_score"],
                "; ".join(r["details"]["required_missing"]),
                "; ".join(label(k) for k in r["details"]["achievements"]),
                r["review_status"], r["notes"],
                "Common pool" if r["source"] == "pool" else "Sent to company")])
        return send_file(io.BytesIO(out.getvalue().encode("utf-8-sig")),
                         mimetype="text/csv", as_attachment=True,
                         download_name=f"ranking_job_{job_id}.csv")

    @app.route("/blind", methods=["POST"])
    def toggle_blind():
        session["blind"] = not session.get("blind")
        back = request.form.get("back", "")
        local = back.startswith("/") and not back.startswith(("//", "/\\"))
        return redirect(back if local else url_for("dashboard"))
