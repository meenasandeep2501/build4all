# ================================================================
# lockdown.py — Protects the folder when intrusion is detected.
# On CRITICAL: sets folder to read-only.
#   → Attacker cannot copy, move or delete any more files.
# After threat cleared: restores normal permissions.
#
# Used by: monitor.py, backend/main.py
#   from lockdown import lockdown_folder, unlock_folder
# ================================================================

import os
import stat

# Tracks whether folder is currently locked
_locked = False


def lockdown_folder(folder_path):
    """
    Makes the entire folder and all files inside it read-only.
    Called by monitor.py when severity = CRITICAL.

    After lockdown:
    - Attacker cannot create new files
    - Attacker cannot modify existing files
    - Attacker cannot delete files
    """
    global _locked
    if _locked:
        return  # already locked — skip

    print(f"[LOCKDOWN] Locking folder: {folder_path}")

    try:
        # Make every file inside the folder read-only
        for filename in os.listdir(folder_path):
            filepath = os.path.join(folder_path, filename)
            if os.path.isfile(filepath):
                os.chmod(filepath, stat.S_IREAD)  # read-only

        # Make the folder itself read-only
        os.chmod(folder_path, stat.S_IREAD | stat.S_IEXEC)

        _locked = True
        print("[LOCKDOWN] Folder locked. Attacker cannot steal more files.\n")

    except Exception as e:
        print(f"[LOCKDOWN] Error: {e}")


def unlock_folder(folder_path):
    """
    Restores normal read/write permissions after threat is cleared.
    Called by backend/main.py when you click Unlock on the dashboard.
    """
    global _locked

    print(f"[LOCKDOWN] Unlocking folder: {folder_path}")

    try:
        # Restore normal permissions to every file
        for filename in os.listdir(folder_path):
            filepath = os.path.join(folder_path, filename)
            if os.path.isfile(filepath):
                os.chmod(filepath, stat.S_IREAD | stat.S_IWRITE)

        # Restore folder permissions
        os.chmod(folder_path, stat.S_IREAD | stat.S_IWRITE | stat.S_IEXEC)

        _locked = False
        print("[LOCKDOWN] Folder unlocked. Normal access restored.\n")

    except Exception as e:
        print(f"[LOCKDOWN] Error: {e}")


def is_locked():
    """Returns True if folder is currently locked."""
    return _locked
