import psutil #for identify and treck the diffrent type of processes
import os

SAFE_PROCESSES = [
    "winword.exe", #microsoft word
    "excel.exe",    #microsoft excel
    "notepad.exe",  #notepad 
    "explorer.exe"  #windows explorer
    "code.exe"      #VS code 
    "acrobat.exe"   #adobe acrobat
]


def get_process_accessing_file(filepath):
    try:
        for proc in psutil.process_iter(['pid','name','open_files']):
            try:
                files = proc.info['open_files']
                if files:
                    for f in files:
                        if filepath.lower() in f.path.lower():
                            return proc.info['name'],proc.info['pid']
            except (psutil.NoSuchProcess,psutil.AccessDenied):
                continue
    except Exception:
        pass
    return None,None

def get_severity(process_name):
    if process_name is None:
        return "LOW"

    process_lower = process_name.lower()

    if process_lower in SAFE_PROCESSES:
        return "LOW"

    suspicious = [
        "cmd.exe",
        "powershell.exe",
        "python.exe",
        "wscript.exe",
        "cscrip.exe",
        "mshata.exe",
        "rundll32.exe"
    ]

    if process_lower in suspicious:
        return "HIGH"

    return "MEDIUM"

def check_access(filepath):
    process_name, pid = get_process_accessing_file(filepath)
    severity = get_severity(process_name)

    result = {
        "file": os.path.basename(filepath),
        "process":process_name or "unknown",
        "pid": pid or 0,
        "severity": severity
    }

    return result

if __name__ == "__main__":
    # Install psutil first
    print("[PROCESS MONITOR] Ready")
    print(f"[PROCESS MONITOR] Tracking {len(SAFE_PROCESSES)} safe processes")
    print("[PROCESS MONITOR] Any process not in safe list = MEDIUM or HIGH alert")