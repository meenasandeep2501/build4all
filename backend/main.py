# ================================================================
# backend/main.py — FastAPI server.
# Reads events from SQLite and serves them to the React dashboard.
# Also handles the /unlock endpoint to decrypt files.
#
# HOW TO RUN:
#   cd backend
#   uvicorn main:app --reload
#   Open: http://localhost:8000/docs  (auto-generated API docs)
# ================================================================

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sys, os

# Add agent folder to path so we can import encrypt + lockdown
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "agent"))

from database import get_all_events, get_alerts
from encrypt  import decrypt_folder
from lockdown import unlock_folder

app = FastAPI(title="SentinelWatch API")

# Allow React frontend to connect from localhost:3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Protected folder path — same as WATCH_FOLDER in monitor.py
WATCH_FOLDER = os.path.join(os.path.dirname(__file__), "..", "agent", "protected_files")

# Admin password for unlocking files from dashboard
# Change this to something strong before deployment
ADMIN_PASSWORD = "sentinel2026"


class UnlockRequest(BaseModel):
    # Request body for POST /unlock
    password: str


# ── Endpoints ───────────────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "SentinelWatch API running"}


@app.get("/events")
def events():
    """
    Returns last 100 events from database.
    Used by Events.jsx page on the dashboard.
    """
    return get_all_events(limit=100)


@app.get("/alerts")
def alerts():
    """
    Returns only MEDIUM, HIGH and CRITICAL events.
    Used by Dashboard.jsx for the live alerts list.
    """
    return get_alerts()


@app.post("/unlock")
def unlock(req: UnlockRequest):
    """
    Decrypts all files and unlocks the folder.
    Called from the dashboard Unlock Files button.
    Requires the admin password set above.
    """
    if req.password != ADMIN_PASSWORD:
        raise HTTPException(status_code=401, detail="Wrong password")

    unlock_folder(WATCH_FOLDER)
    success = decrypt_folder(WATCH_FOLDER)

    if success:
        return {"status": "unlocked", "message": "Files decrypted and restored"}
    else:
        raise HTTPException(status_code=500, detail="Decryption failed — key.key missing?")
