import sqlite3
from pathlib import Path

BASE = Path(__file__).parent
DB_PATH = BASE / "smartcampus.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # EQUIPMENT TABLE
    c.execute("""
    CREATE TABLE IF NOT EXISTS equipment (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT,
        status TEXT DEFAULT 'available',
        assigned_resource_id INTEGER,
        FOREIGN KEY (assigned_resource_id) REFERENCES resources(id)
    )
    """)

    # Users table (Now with email included)
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        email TEXT
    )
    """)

    # --- ADD THIS FIX FOR EXISTING DATABASES ---
    try:
        c.execute("ALTER TABLE users ADD COLUMN email TEXT")
    except sqlite3.OperationalError:
        pass # Column already exists, no problem!

    # Resources table
    c.execute("""
    CREATE TABLE IF NOT EXISTS resources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        type TEXT NOT NULL,
        capacity INTEGER,
        location TEXT,
        status TEXT DEFAULT 'available'
    )
    """)

    # Bookings table
    c.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        resource_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        start_iso TEXT NOT NULL,
        end_iso TEXT NOT NULL,
        purpose TEXT,
        status TEXT DEFAULT 'pending',
        FOREIGN KEY(resource_id) REFERENCES resources(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    # Notifications table
    c.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        message TEXT,
        timestamp TEXT,
        is_read INTEGER DEFAULT 0
    )
    """)

    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == "__main__":
    init_db()