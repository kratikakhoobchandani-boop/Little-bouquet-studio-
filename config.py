from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-before-deploying")
    DATABASE_URL = os.environ.get("DATABASE_URL")
    DATABASE = os.environ.get("DATABASE_PATH", str(BASE_DIR / "instance" / "bouquets.sqlite3"))
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024
    JSON_SORT_KEYS = False
