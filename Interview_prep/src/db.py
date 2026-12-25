import sqlite3
from pathlib import Path

DB = Path(__file__).parent.parent / "progress.db"

def connect():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS attempts "
                "(question_id INTEGER, score INTEGER, "
                "at TEXT DEFAULT CURRENT_TIMESTAMP)")
    return con

def save(question_id, score):
    with connect() as con:
        con.execute("INSERT INTO attempts (question_id, score) VALUES (?, ?)",
                    (question_id, score))

def averages():
    with connect() as con:
        return dict(con.execute(
            "SELECT question_id, AVG(score) FROM attempts GROUP BY question_id"))