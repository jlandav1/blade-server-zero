# app/paths.py
from pathlib import Path

# /myrepo
BASE_DIR = Path(__file__).resolve().parent.parent

# /myrepo/app
APP_DIR = BASE_DIR / "app"

# Optional but often useful
MIGRATIONS_DIR = BASE_DIR / "migrations"
LOGS_DIR = BASE_DIR / "logs"