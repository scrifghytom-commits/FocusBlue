import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.expanduser("~"), ".focusblue", "usage.db")

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS usage_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        process_name TEXT,
        duration_seconds INTEGER
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS whitelist (
        process_name TEXT PRIMARY KEY
    )''')
    conn.commit()
    conn.close()

def add_usage(process_name, seconds=1):
    today = datetime.now().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # 如果今天已有该进程记录，则累加；否则插入
    c.execute("SELECT id, duration_seconds FROM usage_log WHERE date=? AND process_name=?", (today, process_name))
    row = c.fetchone()
    if row:
        c.execute("UPDATE usage_log SET duration_seconds=? WHERE id=?", (row[1] + seconds, row[0]))
    else:
        c.execute("INSERT INTO usage_log (date, process_name, duration_seconds) VALUES (?, ?, ?)", (today, process_name, seconds))
    conn.commit()
    conn.close()

def get_today_stats():
    today = datetime.now().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT process_name, duration_seconds FROM usage_log WHERE date=? ORDER BY duration_seconds DESC", (today,))
    rows = c.fetchall()
    conn.close()
    return rows

def is_whitelisted(process_name):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT 1 FROM whitelist WHERE process_name=?", (process_name,))
    res = c.fetchone()
    conn.close()
    return res is not None
