"""All application settings live here."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE = os.path.join(BASE_DIR, "resume_ai.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
REPORT_FOLDER = os.path.join(BASE_DIR, "generated_reports")

# Upload limits (used from Day 2)
MAX_FILES_PER_BATCH = 100
MAX_CONTENT_LENGTH = 200 * 1024 * 1024  # 200 MB per request
ALLOWED_EXTENSIONS = {".pdf", ".docx"}

# Scoring weights (used from Day 4)
SKILL_WEIGHT = 0.60
SEMANTIC_WEIGHT = 0.40
# Used only when a job asks for achievements: they then count for this share.
ACHIEVEMENT_WEIGHT = 0.15

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

