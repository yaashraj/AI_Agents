import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(__file__).parent.parent / "progress.db"


def connect():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS attempts "
                "(question_id INTEGER, score INTEGER, "
                "at TEXT DEFAULT CURRENT_TIMESTAMP)")
    return con


def save(question_id, score):
    with closing(connect()) as con, con:
        con.execute("INSERT INTO attempts (question_id, score) VALUES (?, ?)",
                    (question_id, score))


def history():
    """Return (latest score per question, id of the last question asked)."""
    with closing(connect()) as con:
        rows = con.execute(
            "SELECT question_id, score FROM attempts ORDER BY rowid").fetchall()
    last_id = rows[-1][0] if rows else None
    return dict(rows), last_id