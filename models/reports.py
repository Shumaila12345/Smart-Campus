import sqlite3
from pathlib import Path

DB = Path(__file__).parent.parent / "database" / "smartcampus.db"

# -------------------------------
# Booking Status Summary
# -------------------------------
def booking_status_summary():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        SELECT status, COUNT(*) 
        FROM bookings
        GROUP BY status
    """)

    rows = c.fetchall()
    conn.close()
    return rows


# -------------------------------
# Resource Usage Report
# -------------------------------
def resource_usage_report():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        SELECT r.name, r.type, COUNT(b.id) AS total_bookings
        FROM resources r
        LEFT JOIN bookings b ON r.id = b.resource_id
        GROUP BY r.id
        ORDER BY total_bookings DESC
    """)

    rows = c.fetchall()
    conn.close()
    return rows


# -------------------------------
# Equipment Status Report
# -------------------------------
def equipment_status_report():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        SELECT status, COUNT(*)
        FROM equipment
        GROUP BY status
    """)

    rows = c.fetchall()
    conn.close()
    return rows
