# ================================================================
# logger.py — Saves all security events to SQLite database.
# This is the memory of the system — every event is stored here.
# Backend reads this database to serve the dashboard.
#
# Used by: monitor.py, integrity.py
#   from logger import log_event, init_db
# ================================================================

import sqlite3
import os
from datetime import datetime

# Path to the database file — stored outside agent/ folder
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "security.db")


def init_db():
    """
    Creates the database and events table if they don't exist.
    Called once by monitor.py on startup.
    Safe to call multiple times.
    """
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp   TEXT NOT NULL,
            file_path   TEXT NOT NULL,
            event_type  TEXT NOT NULL,
            severity    TEXT NOT NULL,
            process     TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()
    print("[LOGGER] Database ready.")


def log_event(file_path, event_type, severity, process):
    """
    Saves one event to the database.
    Called by monitor.py on every file event.
    Called by integrity.py on tamper detection.

    Parameters:
        file_path  — full path of the affected file
        event_type — CREATED / MODIFIED / DELETED / TAMPERED / NEW_FILE
        severity   — LOW / MEDIUM / HIGH / CRITICAL
        process    — name of program that accessed the file
    """
    try:
        conn   = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO events (timestamp, file_path, event_type, severity, process)
            VALUES (?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),  # 2026-12-07T14:32:11
            file_path,
            event_type,
            severity,
            process
        ))

        conn.commit()
        conn.close()
    except Exception as e:
        print(f"[LOGGER] Error saving event: {e}")


if __name__ == "__main__":
    init_db()
    log_event("test.txt", "CREATED", "LOW", "test")
    print("[LOGGER] Test event written. Check database/security.db")
