import json
import sqlite3
from contextlib import closing

DB_FILE = "reports.db"


# Opens the database and makes the table the first time
def connect():
    connection = sqlite3.connect(DB_FILE)
    connection.execute(
        """CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            note TEXT NOT NULL,
            report TEXT NOT NULL
        )"""
    )
    return connection


# Saves one report and returns its id
def save_report(note, report):
    with closing(connect()) as connection:
        cursor = connection.execute(
            "INSERT INTO reports (note, report) VALUES (?, ?)", (note, json.dumps(report))
        )
        connection.commit()
        return cursor.lastrowid


# Returns one report, or None if that id does not exist
def get_report(report_id):
    with closing(connect()) as connection:
        row = connection.execute(
            "SELECT id, created_at, note, report FROM reports WHERE id = ?", (report_id,)
        ).fetchone()
    if row is None:
        return None
    return {"id": row[0], "created_at": row[1], "note": row[2], "report": json.loads(row[3])}


# Returns the id and date of every report, newest first
def list_reports():
    # YOUR TURN: write the SQL between the quotes
    sql = "SELECT id, created_at FROM reports ORDER BY id DESC"
    with closing(connect()) as connection:
        rows = connection.execute(sql).fetchall()
    return [{"id": row[0], "created_at": row[1]} for row in rows]
