import hashlib

def hash_password(password: str) -> str:
    """Convert plain password to a secure hash."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()
