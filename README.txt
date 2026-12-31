RESUME_AI - AI-Based Resume Screening and Ranking System
=========================================================
It sorts and explains resumes.  A person makes every hiring decision.

INSTALL (Windows Command Prompt, project in C:\RESUME_AI)
  cd /d C:\RESUME_AI
  py -3.10 -m venv venv            (skip if the venv folder already exists)
  venv\Scripts\python.exe -m pip install -r requirements.txt
  venv\Scripts\python.exe check_env.py

RUN ON THIS LAPTOP
  Double-click run.bat      (or: venv\Scripts\python.exe app.py)
  Open http://127.0.0.1:5000

SHARE ON THE SAME WI-FI
  Double-click share_on_wifi.bat, choose a site code (the official code), then open
  http://YOUR-IPv4-ADDRESS:5000 on the other device.
  Applicants register freely.  Registering a company from another device
  needs the site code.  HTTP is not encrypted: use only a network you trust.

ACCOUNTS (chosen with the tabs on the front page)
  Applicant: open to anyone.  One resume, apply to companies, mark interest.
  Company: for company officials; registering needs the official code
  (ADMIN-2026 on this laptop, or the site code you choose for Wi-Fi sharing).
  It manages vacancies and sees only the people who applied to them.
  Recruiter: needs the company code.  Sees only their own company's jobs,
  ranked, with people who applied or sent a resume first.

DEMO ACCOUNTS (this laptop only)
  demo.applicant@example.com
  demo.recruiter@example.com
  demo.company@example.com
  Password for all three:  demo1234
  Demo recruiter and demo company: choose one of six companies.
  Company code for a new demo recruiter:  DEMO-2026
  Made-up resumes to upload are in the demo_files folder.
  Open the Recruiter tab once before using the code.

FEATURES TO SHOW
  Applicant > bottom of My profile > Build your resume: fill a form, download
  a PDF or Word resume, or save it to the profile. Details are kept as a draft.
  Companies now cover 21 industries (marine, textiles, agriculture, aviation,
  energy, mining, telecom, automobile and more) with made-up vacancies.
  Candidate page: "Why this score" chart and "Skill gap" study plan.
  Results > tick two people > Compare: who fits better, and why.
  Job > Accuracy check: classmates number the resumes; the app shows how
  closely its order agrees (Spearman correlation).
  Company > Company profile: details and growth that applicants can read.
  Applicant > Companies: top hiring companies (most positions open here).

TRY IT
  Open the site > Recruiter tab > Demo recruiter > "Try with sample data".

LOGOS
  Optional.  See static\logos\README.txt.

TEST
  venv\Scripts\python.exe -m unittest discover tests

BACKUP
  xcopy C:\RESUME_AI D:\RESUME_AI_backup /E /I /Q /Y /EXCLUDE:C:\RESUME_AI\backup_exclude.txt

SCORING
  Overall = 60% skill score + 40% meaning score.
  If the job asks for achievements: 85% of the above + 15% achievement score.
  Skill score = 80% required skills + 20% preferred skills (100% required
  when no preferred skills are given).
  Strong match: skill 75+ and overall 60+.  Possible: skill 50+.  Else Low.
  Experience and education are shown for review and do not change the score.

LIMITS
  No OCR: scanned image resumes are reported as unreadable.
  Skills and achievements are found by matching words, so unusual wording can
  be missed and "no internship" would still count the word internship.
  Fairness across demographic groups has not been evaluated.

FILES
  insights.py              score explanation, comparison, accuracy check
  learning.py              study plans for missing skills
  app.py, screening.py     recruiter pages    services.py   upload handling
  portal.py, companies.py  accounts, job portal
  ai_engine\               reading, skills, matching, ranking, questions
  reports\                 PDF report         templates\, static\  screens
  database.py              SQLite tables      config.py     weights and limits
