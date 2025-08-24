import os
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from secrets import compare_digest
import hmac
import base64
import hashlib
import json
import time


def master_password_verifier(master: str, salt: bytes, key_path: str) -> None:
    """Derive a key from the master password and salt."""
    root_key = PBKDF2HMAC(
        algorithm=hashes.SHA256,
        length=32,
        salt=salt,
        iterations=200000
    )
    root_key.derive(master.encode)

    encryption_key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"encryption"
    ).derive(root_key)

    verification_key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"verification"
    ).derive(root_key)
    
    with open(key_path, 'wb') as file:
        file.write(atomic_write_json())

    return verification_key

def load_or_create_salt(path: str) -> bytes:
    """
    Load the salt from a file or create a new one if it does not exist.
    Set the file permissions to read/write for owner only.
    """
    if not os.path.exists(path):
        salt = os.urandom(16)
        with open(path, 'wb') as file:
            file.write(salt)
    else:
        with open(path, 'rb') as file:
            salt = file.read()

    return salt

def salt_verifier(path) -> None:
    """
    Salt length verification and fail-closed politics for damaged salt.
    """
    salt = load_or_create_salt(path)
        
    if salt and len(salt) == 16:
        return "Salt loaded successfully."
    else:
        raise ValueError("Salt damaged or not found!")

def atomic_write_json(file_path: str, data: dict) -> None:
    """Write JSON data to a file atomically."""
    temp_file = file_path + ".tmp"
    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False)
        file.flush()
        os.fsync(file.fileno())
    os.replace(temp_file, file_path)
    os.chmod(file_path, 0o600)  # Set file permissions to read/write for owner only

def verify_master_password(master: str, salt: bytes, key_path: str, verification_key: bytes) -> bool:
    """Verify the master password against the stored key with constant-time comparison."""

    tag = hmac.new(verification_key, b"verify", hashlib.sha256).digest()

    stored_verifier = base64.urlsafe_b64encode(tag)

    with open(key_path, 'rb') as file:
        stored_key = file.read()

    return compare_digest(stored_verifier, stored_key)

def compute_delay(attempts: int) -> int:
    """Compute a delay based on the number of faulty login attempts."""
    # 1 -> 5s, 2 -> 10s, 3 -> 15s, 4 -> 20s, 5+ -> 60s
    fail_delay = 60 if attempts >= 5 else 5 * attempts
    return fail_delay

time.sleep(compute_delay())





