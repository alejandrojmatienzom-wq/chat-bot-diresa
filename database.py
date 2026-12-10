import sqlite3
from pathlib import Path

def connect(db_path):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    return con

def init_db(db_path):
    with connect(db_path) as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS consultations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            message TEXT NOT NULL,
            age_group TEXT,
            pregnancy TEXT,
            urgent INTEGER NOT NULL,
            category TEXT NOT NULL,
            engine TEXT NOT NULL
        )""")
        con.execute("""
        CREATE TABLE IF NOT EXISTS review_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            suggestion TEXT NOT NULL,
            status TEXT DEFAULT 'Pendiente'
        )""")

def save_consultation(db_path, item):
    with connect(db_path) as con:
        con.execute("""
        INSERT INTO consultations(created_at,message,age_group,pregnancy,urgent,category,engine)
        VALUES(:created_at,:message,:age_group,:pregnancy,:urgent,:category,:engine)
        """, item)

def fetch_consultations(db_path, limit=500):
    with connect(db_path) as con:
        rows = con.execute("SELECT * FROM consultations ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]

def add_review_item(db_path, suggestion):
    with connect(db_path) as con:
        con.execute("INSERT INTO review_queue(suggestion) VALUES(?)", (suggestion,))

def fetch_review_items(db_path):
    with connect(db_path) as con:
        rows = con.execute("SELECT * FROM review_queue ORDER BY id DESC LIMIT 300").fetchall()
        return [dict(r) for r in rows]
