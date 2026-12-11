# ================================================================
# encrypt.py — Protects files using Fernet symmetric encryption.
#
# On CRITICAL (called by monitor.py):
#   encrypt_folder() → all files become unreadable garbage
#   → Attacker who stole copies cannot read them
#
# After threat cleared (called by backend /unlock endpoint):
#   decrypt_folder() → all files restored to normal
#   → Only works if key.key exists on your PC
#
# key.key is generated once and saved automatically.
# NEVER delete key.key — it is the only way to decrypt files.
#
# Used by: monitor.py, backend/main.py
#   from encrypt import encrypt_folder, decrypt_folder
# ================================================================

import os
from cryptography.fernet import Fernet

# Path to the encryption key file — same folder as this script
KEY_FILE = os.path.join(os.path.dirname(__file__), "key.key")

# Files we skip when encrypting — canary files stay readable as bait
SKIP_EXTENSIONS = [".key"]


def get_or_create_key():
    """
    Gets the encryption key.
    If key.key doesn't exist, generates a new one and saves it.
    If key.key exists, loads and returns it.
    """
    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
        print("[ENCRYPT] Key generated and saved to key.key")
    else:
        with open(KEY_FILE, "rb") as f:
            key = f.read()
    return key


def encrypt_folder(folder_path):
    """
    Encrypts every file in the folder using Fernet.
    Called by monitor.py when CRITICAL alert fires.

    Encrypted files get .enc extension: report.docx → report.docx.enc
    Original file is deleted after encryption.
    Attacker who copies .enc file sees unreadable bytes.
    """
    print(f"[ENCRYPT] Encrypting folder: {folder_path}")

    key   = get_or_create_key()
    fern  = Fernet(key)
    count = 0

    for filename in os.listdir(folder_path):
        filepath = os.path.join(folder_path, filename)

        # Skip already-encrypted files and key file
        if not os.path.isfile(filepath):
            continue
        if any(filename.endswith(ext) for ext in SKIP_EXTENSIONS):
            continue
        if filename.endswith(".enc"):
            continue  # already encrypted

        try:
            with open(filepath, "rb") as f:
                data = f.read()

            encrypted = fern.encrypt(data)

            # Write encrypted version
            enc_path = filepath + ".enc"
            with open(enc_path, "wb") as f:
                f.write(encrypted)

            # Remove original
            os.remove(filepath)
            count += 1
        except Exception as e:
            print(f"[ENCRYPT] Could not encrypt {filename}: {e}")

    print(f"[ENCRYPT] {count} files encrypted. Stolen copies are unreadable.\n")


def decrypt_folder(folder_path):
    """
    Decrypts all .enc files back to their original form.
    Called by backend/main.py when you click Unlock on the dashboard.

    Requires key.key to exist — without it decryption is impossible.
    """
    print(f"[ENCRYPT] Decrypting folder: {folder_path}")

    if not os.path.exists(KEY_FILE):
        print("[ENCRYPT] ERROR: key.key not found. Cannot decrypt.")
        return False

    key   = get_or_create_key()
    fern  = Fernet(key)
    count = 0

    for filename in os.listdir(folder_path):
        if not filename.endswith(".enc"):
            continue

        enc_path  = os.path.join(folder_path, filename)
        orig_path = enc_path[:-4]  # remove .enc

        try:
            with open(enc_path, "rb") as f:
                data = f.read()

            decrypted = fern.decrypt(data)

            with open(orig_path, "wb") as f:
                f.write(decrypted)

            os.remove(enc_path)
            count += 1
        except Exception as e:
            print(f"[ENCRYPT] Could not decrypt {filename}: {e}")

    print(f"[ENCRYPT] {count} files decrypted. Files restored to normal.\n")
    return True
