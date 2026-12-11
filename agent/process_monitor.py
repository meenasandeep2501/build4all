# ================================================================
# process_monitor.py — Identifies which program opened a file.
# Uses psutil to scan running processes and find open file handles.
#
# Used by monitor.py:
#   from process_monitor import check_access
#
# TIP: Run VS Code as Administrator for full process access.
# ================================================================

import psutil
import os

# Programs that are SAFE to open files — normal daily use
SAFE_PROCESSES = [
    "winword.exe",    # Microsoft Word
    "excel.exe",      # Microsoft Excel
    "notepad.exe",    # Notepad
    "notepad++.exe",  # Notepad++
    "explorer.exe",   # Windows File Explorer
    "code.exe",       # VS Code
    "acrobat.exe",    # Adobe Reader
]

# Programs that are SUSPICIOUS — commonly used by attackers
SUSPICIOUS_PROCESSES = [
    "cmd.exe",        # Command Prompt
    "powershell.exe", # PowerShell
    "python.exe",     # Python script
    "pythonw.exe",    # Python without window
    "wscript.exe",    # Windows Script Host
    "cscript.exe",    # Command Script Host
    "mshta.exe",      # Used in some malware
    "rundll32.exe",   # Often abused by attackers
]


def get_process_accessing_file(filepath):
    """
    Scans all running processes to find which one has this file open.
    Returns (process_name, pid) or (None, None) if not found.

    May miss fast access — process may close file before we scan.
    Admin rights improve detection rate significantly.
    """
    try:
        for proc in psutil.process_iter(['pid', 'name', 'open_files']):
            try:
                open_files = proc.info['open_files']
                if open_files:
                    for f in open_files:
                        if filepath.lower() in f.path.lower():
                            return proc.info['name'], proc.info['pid']
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue  # process ended or no permission — skip
    except Exception:
        pass
    return None, None


def get_severity(process_name):
    """
    Assigns severity based on process name.
    LOW    → safe program
    MEDIUM → unknown or not found (suspicious by default)
    HIGH   → known attack tool
    """
    if process_name is None:
        return "MEDIUM"  # unknown = suspicious

    p = process_name.lower()

    if p in SAFE_PROCESSES:
        return "LOW"

    if p in SUSPICIOUS_PROCESSES:
        return "HIGH"

    return "MEDIUM"  # any unrecognised process


def check_access(filepath):
    """
    Main function called by monitor.py on every file event.
    Returns a dict with process info and severity.

    monitor.py then checks is_canary() and may upgrade to CRITICAL.
    """
    process_name, pid = get_process_accessing_file(filepath)
    severity = get_severity(process_name)

    return {
        "file"    : os.path.basename(filepath),
        "process" : process_name or "unknown",
        "pid"     : pid or 0,
        "severity": severity
    }


if __name__ == "__main__":
    print("[PROCESS MONITOR] psutil installed correctly")
    print(f"[PROCESS MONITOR] Safe processes    : {len(SAFE_PROCESSES)}")
    print(f"[PROCESS MONITOR] Suspect processes : {len(SUSPICIOUS_PROCESSES)}")
