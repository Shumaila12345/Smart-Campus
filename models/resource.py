import sqlite3
from pathlib import Path

DB = Path(__file__).parent.parent / "database" / "smartcampus.db"

def add_resource(name, rtype, capacity=None, location=None):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        INSERT INTO resources (name, type, capacity, location)
        VALUES (?, ?, ?, ?)
    """, (name, rtype, capacity, location))

    conn.commit()
    conn.close()

def list_resources():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        SELECT id, name, type, capacity, location, status
        FROM resources
    """)

    rows = c.fetchall()
    conn.close()
    return rows
import sqlite3
from database.db_setup import DB_PATH

def search_resources(keyword="", rtype=""):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    query = """
    SELECT * FROM resources
    WHERE name LIKE ?
    AND type LIKE ?
    """

    cur.execute(query, (f"%{keyword}%", f"%{rtype}%"))
    rows = cur.fetchall()
    conn.close()
    return rows
