"""Save uploaded resumes, read them and score them."""
import hashlib
import io
import json
import logging
import os

from werkzeug.datastructures import FileStorage

from ai_engine import resume_parser as parser
from ai_engine.ranking_engine import evaluate
from database import log_activity
from text_utils import split_skills

log = logging.getLogger("resume_ai")


def split_job_skills(job):
    return (split_skills(job["required_skills"]),
            split_skills(job["preferred_skills"]))


def safe_name(filename):
    """Keep only the file name, for display."""
    return os.path.basename((filename or "").replace("\\", "/"))[:150] or "file"


def score_resume(db, job, resume, matcher, source="direct"):
    """source: 'direct' = sent to this company, 'pool' = common resume pool."""
    required, preferred = split_job_skills(job)
    skill, semantic, overall, details = evaluate(
        job, required, preferred, resume["raw_text"],
        resume["candidate_name"], matcher)
    db.execute(
        """INSERT INTO evaluations (job_id, resume_id, skill_score,
               semantic_score, overall_score, details_json, source)
           VALUES (?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT (job_id, resume_id) DO UPDATE SET
               skill_score = excluded.skill_score,
               semantic_score = excluded.semantic_score,
               overall_score = excluded.overall_score,
               details_json = excluded.details_json,
               source = CASE WHEN excluded.source = 'direct' THEN 'direct'
                             ELSE evaluations.source END""",
        (job["id"], resume["id"], skill, semantic, overall,
         json.dumps(details), source))
    return overall


def rescore_job(db, job, matcher):
    rows = db.execute(
        """SELECT r.*, e.source FROM resumes r
           JOIN evaluations e ON e.resume_id = r.id
           WHERE e.job_id = ?""", (job["id"],)).fetchall()
    for resume in rows:
        score_resume(db, job, resume, matcher, resume["source"])
    return len(rows)


def sync_pool(db, job, matcher):
    """Add consenting applicants' resumes to this job's list, remove those
    who withdrew consent.  Resumes sent to the company are marked first."""
    db.execute(
        """DELETE FROM evaluations WHERE job_id = ? AND source = 'pool'
           AND resume_id NOT IN (SELECT resume_id FROM users
               WHERE consent = 1 AND resume_id IS NOT NULL)""", (job["id"],))
    rows = db.execute(
        """SELECT r.*,
                  EXISTS (SELECT 1 FROM applications a JOIN jobs j ON j.id = a.job_id
                          WHERE a.user_id = u.id AND j.company_id = ?) AS applied
           FROM users u JOIN resumes r ON r.id = u.resume_id
           WHERE u.consent = 1 AND r.status = 'ok' AND r.id NOT IN
               (SELECT resume_id FROM evaluations WHERE job_id = ?)""",
        (job["company_id"], job["id"])).fetchall()
    for resume in rows:
        score_resume(db, job, resume, matcher,
                     "direct" if resume["applied"] else "pool")
    db.commit()


def store_resume(db, upload, folder, company_id=None):
    """Check, save and read one file.  Returns (resume row, error message).
    Unreadable files are remembered only for a recruiter's own upload."""
    name = safe_name(upload.filename)
    extension = os.path.splitext(name)[1].lower()
    if extension not in (".pdf", ".docx"):
        return None, "Only PDF and DOCX files are accepted."
    data = upload.read(parser.MAX_FILE_BYTES + 1)
    if not data:
        return None, "The file is empty."
    if len(data) > parser.MAX_FILE_BYTES:
        return None, "The file is larger than 10 MB."
    if not data.startswith(b"%PDF" if extension == ".pdf" else b"PK"):
        return None, f"The content is not a real {extension[1:].upper()} file."

    digest = hashlib.sha256(data).hexdigest()
    find = "SELECT * FROM resumes WHERE file_hash = ?"
    resume = db.execute(find, (digest,)).fetchone()
    if resume is not None and resume["status"] == "ok":
        return resume, None

    stored = digest + extension
    path = os.path.join(folder, stored)
    with open(path, "wb") as handle:
        handle.write(data)
    try:
        text = parser.extract_text(path, extension)
        values = (name, stored, parser.find_name(text), parser.find_email(text),
                  parser.find_phone(text), text, "ok", None, company_id)
    except parser.ParseError as error:
        os.remove(path)
        if company_id is None:
            return None, str(error)
        values = (name, "", None, None, None, "", "failed", str(error),
                  company_id)
    db.execute(
        """INSERT INTO resumes (file_hash, original_name, stored_name,
               candidate_name, email, phone, raw_text, status, error_message,
               company_id)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT (file_hash) DO UPDATE SET
               original_name = excluded.original_name,
               stored_name = excluded.stored_name,
               candidate_name = excluded.candidate_name,
               email = excluded.email, phone = excluded.phone,
               raw_text = excluded.raw_text, status = excluded.status,
               error_message = excluded.error_message,
               company_id = excluded.company_id""",
        (digest,) + values)
    resume = db.execute(find, (digest,)).fetchone()
    return resume, resume["error_message"]


def process_upload(db, job, upload, folder, matcher):
    """A recruiter's upload.  Always returns a result; never fails silently."""
    name = safe_name(upload.filename)

    def result(status, message):
        return {"file": name, "status": status, "message": message}

    resume, error = store_resume(db, upload, folder, job["company_id"])
    if error:
        if resume is not None:
            log_activity(db, f"Could not read {name}: {error}", job["company_id"])
            db.commit()
        return result("error", error)
    if db.execute("SELECT 1 FROM evaluations WHERE job_id = ? AND resume_id = ? "
                  "AND source = 'direct'", (job["id"], resume["id"])).fetchone():
        return result("skipped", "Already uploaded for this job.")
    try:
        overall = score_resume(db, job, resume, matcher)
    except Exception:
        log.exception("Scoring failed for %s", name)
        db.rollback()
        return result("error", "Scoring failed. See the Command Prompt window.")
    log_activity(db, f"Scored {name} for {job['title']}: {overall:g}%",
                 job["company_id"])
    db.commit()
    return result("ok", f"Scored {overall:g}%")


def refresh_samples(db, job, files, folder, matcher):
    """Swap the sample resumes of an earlier version for today's files.
    Status, notes and messages stay with each person."""
    for name, content in files:
        old = db.execute(
            """SELECT r.* FROM resumes r JOIN evaluations e ON e.resume_id = r.id
               WHERE e.job_id = ? AND r.original_name = ?""",
            (job["id"], name)).fetchone()
        if old is None or old["file_hash"] == hashlib.sha256(content).hexdigest():
            continue
        if "Fictional sample resume" not in old["raw_text"]:
            continue  # not one of ours
        resume, error = store_resume(
            db, FileStorage(io.BytesIO(content), filename=name), folder,
            old["company_id"])
        if error:
            continue
        db.execute("UPDATE OR REPLACE evaluations SET resume_id = ? "
                   "WHERE resume_id = ? AND job_id = ?",
                   (resume["id"], old["id"], job["id"]))
        score_resume(db, job, resume, matcher)
    remove_orphans(db, folder)
    db.commit()


def remove_orphans(db, folder):
    """Delete stored files that no job and no applicant uses any more."""
    rows = db.execute(
        """SELECT id, stored_name FROM resumes WHERE status = 'ok'
           AND id NOT IN (SELECT resume_id FROM evaluations)
           AND id NOT IN (SELECT resume_id FROM users
                          WHERE resume_id IS NOT NULL)""").fetchall()
    for row in rows:
        path = os.path.join(folder, row["stored_name"])
        if row["stored_name"] and os.path.isfile(path):
            os.remove(path)
        db.execute("DELETE FROM resumes WHERE id = ?", (row["id"],))
