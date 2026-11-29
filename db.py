import sqlite3
from pathlib import Path
from datetime import datetime
DB_PATH = "devdial.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)

    conn.execute("CREATE TABLE IF NOT EXISTS setting (key TEXT PRIMARY KEY, value TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS sessions (id INTEGER PRIMARY KEY AUTOINCREMENT, " \
    "tag TEXT, target_seconds INTEGER, verified_seconds INTEGER, start_hackatime_seconds INTEGER" \
    ", status TEXT, started_at TEXT)")
    conn.commit()
    conn.close()

def start_session(tag, target_seconds, start_hackatime_seconds):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE sessions SET status = 'cancelled' WHERE status IN ('running', 'paused')")
    cur = conn.execute("INSERT INTO sessions (tag, target_seconds, verified_seconds" \
    ", start_hackatime_seconds, status, started_at) VALUES (?, ?, ?, ?, ?, ?)", 
    (tag, target_seconds, 0, start_hackatime_seconds, "running", datetime.now().isoformat()))
    session_id = cur.lastrowid
    conn.commit()
    conn.close()
    return session_id

def update_session(session_id, verified_seconds, status):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE sessions SET verified_seconds=?, status=? WHERE id=?", (verified_seconds, status, session_id))
    conn.commit()
    conn.close()

def get_active_session():
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT * FROM sessions WHERE status IN ('running','paused') ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return row

def set_setting(key, value):
    conn = sqlite3.connect(DB_PATH)

    conn.execute("INSERT OR REPLACE INTO setting (key, value) VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()

def get_setting(key):
    conn = sqlite3.connect(DB_PATH)

    row = conn.execute("SELECT value FROM setting WHERE key = ?", (key,)).fetchone()
    conn.close()
    if row:
        return row[0]
    else:
        return None

def get_recent_session(limit=5):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sessions ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return rows

if __name__ == "__main__":
    init_db()
    sid = start_session('devdial', 3000, 1200)
    update_session(sid, 600, "paused")
    print(get_active_session())