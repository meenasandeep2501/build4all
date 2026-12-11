# ================================================================
# canary.py — Creates and manages trap (canary) files.
# Files are named like real sensitive data so attacker cannot
# identify which files are traps.
#
# Used by monitor.py:
#   from canary import is_canary, create_canaries
# ================================================================

import os

# Must match WATCH_FOLDER in monitor.py
WATCH_FOLDER = "protected_files"

# Trap file names — look like real sensitive corporate files.
# Real users never open these.
# Any access = attacker confirmed.
CANARY_FILES = [
    "Q4_Financial_Report_2025.xlsx",
    "employee_salaries_private.csv",
    "server_passwords_backup.txt",
    "client_database_export.csv",
    "admin_credentials_old.txt"
]


def create_canaries():
    """
    Creates all canary files in WATCH_FOLDER.
    Called by monitor.py on startup.
    Safe to call multiple times — skips existing files.
    """
    os.makedirs(WATCH_FOLDER, exist_ok=True)

    for filename in CANARY_FILES:
        filepath = os.path.join(WATCH_FOLDER, filename)
        if not os.path.exists(filepath):
            with open(filepath, 'w') as f:
                f.write("CONFIDENTIAL — DO NOT DISTRIBUTE\n")
                f.write("Authorised personnel only.\n")
            print(f"[CANARY] Trap created  : {filename}")
        else:
            print(f"[CANARY] Trap exists   : {filename}")

    print(f"[CANARY] {len(CANARY_FILES)} traps active.\n")


def is_canary(filepath):
    """
    Returns True if the accessed file is one of our traps.
    Called by monitor.py on every file event.

    True  → monitor upgrades severity to CRITICAL
    False → severity stays as process_monitor decided
    """
    filename = os.path.basename(filepath)
    return filename in CANARY_FILES


if __name__ == "__main__":
    print("[CANARY] Creating trap files...\n")
    create_canaries()
    print("Open protected_files in File Explorer to see them.")
