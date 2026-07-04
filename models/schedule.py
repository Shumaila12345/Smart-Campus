import sqlite3
from datetime import datetime
from pathlib import Path

DB = Path(__file__).parent.parent / "database" / "smartcampus.db"

def overlaps(s1, e1, s2, e2):
    return not (e1 <= s2 or s1 >= e2)

def check_conflict(resource_id, start_iso, end_iso):
    start = datetime.fromisoformat(start_iso)
    end = datetime.fromisoformat(end_iso)

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        SELECT start_iso, end_iso
        FROM bookings
        WHERE resource_id = ? AND status = 'approved'
    """, (resource_id,))

    for row in c.fetchall():
        s2 = datetime.fromisoformat(row[0])
        e2 = datetime.fromisoformat(row[1])

        if overlaps(start, end, s2, e2):
            conn.close()
            return True

    conn.close()
    return False
