import json
import sqlite3
from pathlib import Path
from flask import current_app
from models import Bouquet

SQLITE_SCHEMA = '''
CREATE TABLE IF NOT EXISTS bouquets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    public_id TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL,
    config_json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_bouquets_public_id ON bouquets(public_id);
'''

POSTGRES_SCHEMA = '''
CREATE TABLE IF NOT EXISTS bouquets (
    id BIGSERIAL PRIMARY KEY,
    public_id TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL,
    config_json TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_bouquets_public_id ON bouquets(public_id);
'''

def using_postgres():
    return bool(current_app.config.get("DATABASE_URL"))

def get_db():
    if using_postgres():
        import psycopg
        from psycopg.rows import dict_row
        url = current_app.config["DATABASE_URL"]
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        return psycopg.connect(url, row_factory=dict_row)
    db = sqlite3.connect(current_app.config["DATABASE"])
    db.row_factory = sqlite3.Row
    return db

def init_db():
    if not using_postgres():
        db_path = Path(current_app.config["DATABASE"])
        db_path.parent.mkdir(parents=True, exist_ok=True)
    db = get_db()
    if using_postgres():
        for statement in POSTGRES_SCHEMA.split(";"):
            if statement.strip():
                db.execute(statement)
    else:
        db.executescript(SQLITE_SCHEMA)
    db.commit()
    db.close()

def save_bouquet(public_id, config):
    db = get_db()
    placeholder = "%s" if using_postgres() else "?"
    db.execute(
        f"INSERT INTO bouquets(public_id, created_at, config_json) VALUES ({placeholder}, {placeholder}, {placeholder})",
        (public_id, Bouquet.timestamp(), json.dumps(config, ensure_ascii=False))
    )
    db.commit()
    db.close()

def get_bouquet(public_id):
    db = get_db()
    placeholder = "%s" if using_postgres() else "?"
    row = db.execute(
        f"SELECT public_id, created_at, config_json FROM bouquets WHERE public_id = {placeholder}",
        (public_id,)
    ).fetchone()
    db.close()
    return Bouquet.from_row(row) if row else None
