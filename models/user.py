import sqlite3
from pathlib import Path
from utils.helpers import hash_password

DB = Path(__file__).parent.parent / "database" / "smartcampus.db"

def create_user(username, password, role="student", email=None):
    pw_hash = hash_password(password)
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    try:
        c.execute("""
            INSERT INTO users (username, password, role, email)
            VALUES (?, ?, ?, ?)
        """, (username, pw_hash, role, email))
        conn.commit()
        conn.close()
        return True, "User created successfully!"
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Username already exists."

def authenticate(username, password):
    pw_hash = hash_password(password)
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        SELECT id, role FROM users
        WHERE username = ? AND password = ?
    """, (username, pw_hash))

    row = c.fetchone()
    conn.close()

    if row:
        return True, {"id": row[0], "role": row[1]}
    return False, None
