# RESUME_AI: AI-Based Resume Screening and Ranking System

A web app that reads resumes, ranks them against a job, and explains each score in plain language.
It supports a recruiter. **A person makes every hiring decision**; the score is a match indicator, not a prediction of hiring success.

Semester project, built with Python 3.10, Flask and SQLite. Runs on a normal laptop (CPU only).

## What it does
- Reads PDF and Word resumes and finds skills, education, experience and achievements.
- Scores each resume: **60% skill match + 40% meaning match** (sentence-transformer `all-MiniLM-L6-v2`, with a TF-IDF fallback).
- Explains every score: why this score chart, missing skills, interview questions, side-by-side comparison, accuracy check (Spearman rank correlation against human ranking).
- Fairness by design: names, photos, age, gender, religion, caste, disability and similar details are never used for ranking. A fairness review page lists what was excluded.
- Job portal around it: Applicant, Recruiter and Company logins, 119 companies in 21 industries (made-up demo vacancies), apply with one resume, skill-gap study plans.
- Resume builder for applicants: download a professional PDF or Word resume.
- PDF report for each ranking.

## Run it (Windows)
```
py -3.10 -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe check_env.py
venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:5000 . Demo logins are on the sign-in page (password `demo1234`).

## Tests
```
venv\Scripts\python.exe -m unittest discover tests
```
69 tests.

## Limits
- No OCR: scanned image resumes are reported as unreadable.
- Skills are found by matching words, so unusual wording can be missed.
- Fairness across demographic groups has not been formally evaluated.
- Companies and vacancies are demo data; company names are real, the vacancies are made up.
