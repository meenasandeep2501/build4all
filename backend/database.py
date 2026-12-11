# ================================================================
# backend/database.py — Reads events from SQLite database.
# The agent (logger.py) writes to this database.
# The backend (main.py) reads from it to serve the dashboard.
#
# Used by backend/main.py:
#   from database import get_all_events, get_alerts
# ================================================================

import sqlite3
import os

# Path to database — same file logger.py writes to
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "security.db")


def get_connection():
    """Opens and returns a SQLite connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # rows behave like dicts
    return conn


def get_all_events(limit=100):
    """
    Returns the last N events, newest first.
    Used by GET /events endpoint.
    """
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM events ORDER BY id DESC LIMIT ?",
            (limit,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    except Exception:
        return []  # return empty list if database not ready yet


def get_alerts():
    """
    Returns only MEDIUM, HIGH and CRITICAL events, newest first.
    Used by GET /alerts endpoint — shown on dashboard alert list.
    """
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM events
            WHERE severity IN ('MEDIUM', 'HIGH', 'CRITICAL')
            ORDER BY id DESC
            LIMIT 50
        """)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    except Exception:
        return []
