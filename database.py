# Vocabulary Quest - SQLite database functions
# Stores learning sessions and quiz results on the local computer.

import json
import sqlite3
from pathlib import Path
from contextlib import closing

DB_PATH = Path(__file__).with_name('vocabulary.db')


def initialize_database():
    """Create the sessions table if it does not already exist."""
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            language TEXT NOT NULL,
            topic TEXT NOT NULL,
            vocabulary TEXT NOT NULL,
            score INTEGER,
            total INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )''')


def save_session(language, topic, words):
    """Save a lesson and return its unique session ID."""
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        cursor = conn.execute('''INSERT INTO sessions (language, topic, vocabulary)
            VALUES (?, ?, ?)''', (language, topic, json.dumps(words, ensure_ascii=False)))
        return cursor.lastrowid


def save_score(session_id, score, total):
    """Update a saved lesson with the user's most recent quiz score."""
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        conn.execute('UPDATE sessions SET score = ?, total = ? WHERE id = ?',
                     (score, total, session_id))


def get_sessions():
    """Retrieve all saved lessons, newest first, as dictionaries."""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row
        records = [dict(row) for row in conn.execute('SELECT * FROM sessions ORDER BY id DESC')]
    for record in records:
        record['vocabulary'] = json.loads(record['vocabulary'])
    return records
