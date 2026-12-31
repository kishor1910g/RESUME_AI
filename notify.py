"""The email an applicant gets when a recruiter shortlists them.

By default the message is saved and shown on screen (demo mode).  To send
real emails, set RESUME_AI_SMTP_USER and RESUME_AI_SMTP_PASSWORD (for Gmail,
an app password) before starting the site.
"""
import os
import smtplib
import ssl
from email.message import EmailMessage

from config import SITE_NAME


def shortlist_text(name, job_title, company, applied=True):
    subject = f"Your resume was selected for an interview - {job_title}"
    found = ("reviewed your resume" if applied else
             "found your resume in the shared list")
    body = (f"Hello {name},\n\n"
            f"Good news. {company} has {found} for the "
            f"{job_title} vacancy and selected you for an interview.\n\n"
            "The recruiter will send the date and time. "
            "You can reply on the Messages page.\n\n"
            f"Best wishes,\n{SITE_NAME} on behalf of {company}")
    return subject, body


def send_real(to_email, subject, body):
    """Send by SMTP if it is set up.  Returns True or False; never raises."""
    user = os.environ.get("RESUME_AI_SMTP_USER")
    password = os.environ.get("RESUME_AI_SMTP_PASSWORD")
    if not user or not password:
        return False
    message = EmailMessage()
    message["From"], message["To"], message["Subject"] = user, to_email, subject
    message.set_content(body)
    try:
        host = os.environ.get("RESUME_AI_SMTP_HOST", "smtp.gmail.com")
        with smtplib.SMTP_SSL(host, 465, timeout=15,
                              context=ssl.create_default_context()) as smtp:
            smtp.login(user, password)
            smtp.send_message(message)
        return True
    except (OSError, smtplib.SMTPException):
        return False
