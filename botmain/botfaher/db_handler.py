import sqlite3
from datetime import datetime

DB_NAME = "tracker.db"

def get_conn():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # чтобы работать с результатами как с dict
    return conn

def init_db():
    conn = get_conn()
    conn.execute('''CREATE TABLE IF NOT EXISTS records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        date TEXT,
        mood INTEGER,
        work_hours REAL,
        sleep_hours REAL,
        comment TEXT
    )''')
    conn.execute('''CREATE TABLE IF NOT EXISTS settings (
        user_id INTEGER PRIMARY KEY,
        reminder_hour INTEGER DEFAULT 20
    )''')
    conn.commit()
    conn.close()

def add_record(user_id, mood, work_hours, sleep_hours, comment):
    conn = get_conn()
    date = datetime.now().strftime("%Y-%m-%d")
    conn.execute("INSERT INTO records (user_id, date, mood, work_hours, sleep_hours, comment) VALUES (?, ?, ?, ?, ?, ?)",
                 (user_id, date, mood, work_hours, sleep_hours, comment))
    conn.commit()
    conn.close()

def get_history(user_id, limit=7):
    conn = get_conn()
    cur = conn.execute("SELECT date, mood, work_hours, sleep_hours, comment FROM records WHERE user_id=? ORDER BY date DESC LIMIT ?", (user_id, limit))
    rows = cur.fetchall()
    conn.close()
    return rows

def clear_data(user_id):
    conn = get_conn()
    conn.execute("DELETE FROM records WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()