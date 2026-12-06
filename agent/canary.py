import os # it is used to intrect with filesystem creation and another imp join typeof oprations

WATCH_FOLDER = "protected_files"

CANARY_FILES = [
    "Q4_Financial_Report_2025.xlsx",
    "employee_salaries_private.csv",
    "server_passwords_backup.txt",
    "client_database_export.csv",
    "admin_credentials_old.txt"
]


def create_canaries():
    os.makedirs(WATCH_FOLDER,exist_ok=True)
    created = []

    for filename in CANARY_FILES:
        filepath=os.path.join(WATCH_FOLDER,filename)
        if not os.path.exists(filepath):
            with open(filepath,'w') as f:
                f.write("CONFIDENCISL - DO NOT DESTRIBUTE\n")
                f.write("This file contain sansetive organizational data.\n")
            created.append(filename)
            print(f"[CANARY] Created: {filename}")
        else: 
            print(f"[CANARY] Already exists: {filename}")


    print(f"\n[CANARY] {len(created)} canary files created in {WATCH_FOLDER}")
    return CANARY_FILES


def is_canary(filepath):
    filename = os.path.basename(filepath)
    return filename in CANARY_FILES

if __name__ == "__main__":
    create_canaries()