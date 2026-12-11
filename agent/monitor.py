# ================================================================
# monitor.py — THE MAIN FILE. Run this to start SentinelWatch.
# This file is the brain. It imports and connects every other file.
#
# HOW TO RUN:
#   cd agent
#   python monitor.py
# ================================================================

import time
import os
import threading
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# ── Import our own agent files ──────────────────────────────────
from canary          import is_canary, create_canaries
from process_monitor import check_access
from integrity       import start_integrity_checker
from logger          import log_event, init_db
from lockdown        import lockdown_folder, unlock_folder
from encrypt         import encrypt_folder

# ── Config ──────────────────────────────────────────────────────
# Change this path to protect any folder on your PC.
# Example: r"C:\Users\meena\Documents\important"
WATCH_FOLDER = "protected_files"

# Backend URL — where events are sent (Day 4)
# Change this to your Railway URL after deployment
BACKEND_URL = "http://localhost:8000"


class SecurityHandler(FileSystemEventHandler):
    """
    watchdog calls on_created / on_modified / on_deleted
    automatically whenever something changes in WATCH_FOLDER.
    We handle every event in handle_event().
    """

    def handle_event(self, event_type, event):
        if event.is_directory:
            return  # skip folder events

        filepath = event.src_path
        filename = os.path.basename(filepath)

        # ── Step 1: Find which program accessed the file ────────────
        result   = check_access(filepath)
        process  = result["process"]
        severity = result["severity"]

        # ── Step 2: Check if this is a canary trap file ─────────────
        # If yes, upgrade severity to CRITICAL regardless of process
        if is_canary(filepath):
            severity = "CRITICAL"

        # ── Step 3: Print alert to terminal ─────────────────────────
        label = f"[{severity}]"
        print(f"{label:12} {event_type:10} {filename:35} | {process}")

        # ── Step 4: Save event to database ──────────────────────────
        log_event(
            file_path  = filepath,
            event_type = event_type,
            severity   = severity,
            process    = process
        )

        # ── Step 5: React based on severity ─────────────────────────
        if severity == "CRITICAL":
            print(f"\n{'!' * 60}")
            print("  !!! CANARY ACCESSED — INTRUDER DETECTED !!!")
            print(f"  File    : {filepath}")
            print(f"  Process : {process}")
            print(f"{'!' * 60}\n")
            # Encrypt FIRST. lockdown_folder() marks every file
            # read-only, and Windows refuses os.remove() on a read-only
            # file -- so locking first leaves the plaintext sitting on
            # disk next to the .enc copy, defeating the encryption.
            encrypt_folder(WATCH_FOLDER)
            # Then freeze the folder so nothing more can be written.
            lockdown_folder(WATCH_FOLDER)

        elif severity == "HIGH":
            print(f"  >> WARNING: {process} accessed {filename}\n")

    # watchdog calls these automatically ─────────────────────────
    def on_created(self, event):
        self.handle_event("CREATED", event)

    def on_modified(self, event):
        self.handle_event("MODIFIED", event)

    def on_deleted(self, event):
        self.handle_event("DELETED", event)


def start_monitor():
    # Create protected folder if it does not exist
    os.makedirs(WATCH_FOLDER, exist_ok=True)

    # Initialise the SQLite database
    init_db()

    # Create canary trap files inside the protected folder
    create_canaries()

    # Start integrity checker in background thread
    # It hashes all files now and re-checks every 30 seconds
    t = threading.Thread(
        target=start_integrity_checker,
        args=(WATCH_FOLDER,),
        daemon=True

        
    )
    t.start()

    # Start watchdog file system observer
    handler  = SecurityHandler()
    observer = Observer()
    observer.schedule(handler, path=WATCH_FOLDER, recursive=True)
    observer.start()

    print(f"\n[SENTINEL] Protecting : {WATCH_FOLDER}")
    print("[SENTINEL] Press Ctrl+C to stop\n")
    print(f"{'─'*65}")
    print(f"{'SEVERITY':12} {'EVENT':10} {'FILE':35} | PROCESS")
    print(f"{'─'*65}\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[SENTINEL] Stopped.")
        observer.stop()
    observer.join()


if __name__ == "__main__":
    start_monitor()
