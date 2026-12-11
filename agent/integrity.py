# ================================================================
# integrity.py — File tampering detection using SHA-256 hashes.
# Takes a fingerprint of every file on startup.
# Re-checks every 30 seconds.
# If fingerprint changes = file was secretly modified.
#
# Used by monitor.py:
#   from integrity import start_integrity_checker
# ================================================================

import hashlib
import os
import time
from logger import log_event  # save tamper events to database


def hash_file(filepath):
    """
    Creates a SHA-256 fingerprint of a file.
    Same file = same hash every time.
    Modified file = completely different hash.
    Returns hex string like: a3f1b2c9...
    """
    sha256 = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            # Read in chunks — handles large files without memory issues
            for chunk in iter(lambda: f.read(4096), b""):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception:
        return None  # file may be locked or deleted


def hash_all_files(folder):
    """
    Hashes every file in the protected folder.
    Returns a dict: { filepath: hash_string }
    """
    hashes = {}
    for filename in os.listdir(folder):
        filepath = os.path.join(folder, filename)
        if os.path.isfile(filepath):
            h = hash_file(filepath)
            if h:
                hashes[filepath] = h
    return hashes


def start_integrity_checker(folder, interval=30):
    """
    Runs in a background thread (started by monitor.py).
    1. Takes initial hash of all files.
    2. Every 30 seconds: re-hashes and compares.
    3. If any hash changed: logs TAMPER event.

    interval = seconds between checks (default 30)
    """
    print(f"[INTEGRITY] Started. Checking every {interval}s.")

    # Take initial fingerprints
    baseline = hash_all_files(folder)
    print(f"[INTEGRITY] {len(baseline)} files fingerprinted.\n")

    while True:
        time.sleep(interval)

        current = hash_all_files(folder)

        for filepath, current_hash in current.items():
            original_hash = baseline.get(filepath)

            if original_hash is None:
                # New file appeared — log it
                print(f"[INTEGRITY] NEW FILE   : {os.path.basename(filepath)}")
                log_event(filepath, "NEW_FILE", "MEDIUM", "integrity_checker")
                baseline[filepath] = current_hash

            elif current_hash != original_hash:
                # Hash changed = file was modified
                print(f"[INTEGRITY] TAMPERED   : {os.path.basename(filepath)}")
                log_event(filepath, "TAMPERED", "HIGH", "integrity_checker")
                # Update baseline so we don't repeat the alert
                baseline[filepath] = current_hash
