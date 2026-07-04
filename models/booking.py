import sqlite3
from pathlib import Path

from database.db_setup import DB_PATH

DB = Path(__file__).parent.parent / "database" / "smartcampus.db"

def create_booking(resource_id, user_id, start_iso, end_iso, purpose):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        INSERT INTO bookings (resource_id, user_id, start_iso, end_iso, purpose, status)
        VALUES (?, ?, ?, ?, ?, 'pending')
    """, (resource_id, user_id, start_iso, end_iso, purpose))

    conn.commit()
    conn.close()
    return True

def list_bookings():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        SELECT b.id, r.name, u.username, b.start_iso, b.end_iso, b.purpose, b.status
        FROM bookings b
        JOIN resources r ON b.resource_id = r.id
        JOIN users u ON b.user_id = u.id
        ORDER BY b.start_iso
    """)

    rows = c.fetchall()
    conn.close()
    return rows

def list_pending_bookings():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        SELECT b.id, b.resource_id, r.name, u.username, b.start_iso, b.end_iso, b.purpose
        FROM bookings b
        JOIN resources r ON b.resource_id = r.id
        JOIN users u ON b.user_id = u.id
        WHERE b.status = 'pending'
    """)

    rows = c.fetchall()
    conn.close()
    return rows


def update_booking_status(booking_id, status):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("UPDATE bookings SET status = ? WHERE id = ?", (status, booking_id))

    conn.commit()
    conn.close()
def get_booking_details(booking_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        SELECT b.resource_id, b.user_id, b.start_iso, b.end_iso, b.purpose, b.status, 
               u.email, r.name
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN resources r ON b.resource_id = r.id
        WHERE b.id = ?
    """, (booking_id,))

    row = c.fetchone()
    conn.close()

    if row:
        return {
            "resource_id": row[0],
            "user_id": row[1],
            "start": row[2],
            "end": row[3],
            "purpose": row[4],
            "status": row[5],
            "user_email": row[6],    # Now we have the email!
            "resource_name": row[7]  # Now we have the name!
        }
    return None
import sqlite3
from pathlib import Path

DB = Path(__file__).parent.parent / "database" / "smartcampus.db"

def check_conflict(resource_id, new_start, new_end):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    # Check if any APPROVED booking overlaps with new booking
    c.execute("""
        SELECT id 
        FROM bookings
        WHERE resource_id = ?
        AND status = 'approved'
        AND (
            (start_iso <= ? AND end_iso > ?) OR
            (start_iso < ? AND end_iso >= ?) OR
            (? <= start_iso AND ? >= end_iso)
        )
    """, (resource_id, new_start, new_start, new_end, new_end, new_start, new_end))

    conflict = c.fetchone()
    conn.close()

    return conflict is not None
def list_bookings_for_user(user_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        SELECT b.id, r.name, b.start_iso, b.end_iso, b.purpose, b.status
        FROM bookings b
        JOIN resources r ON b.resource_id = r.id
        WHERE b.user_id = ?
        ORDER BY b.start_iso DESC
    """, (user_id,))

    rows = c.fetchall()
    conn.close()
    return rows
def get_resource_schedule(resource_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
        SELECT 
            b.id,
            u.username,
            b.start_iso,
            b.end_iso,
            b.purpose,
            b.status
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        WHERE b.resource_id = ?
        ORDER BY b.start_iso
    """, (resource_id,))

    rows = c.fetchall()
    conn.close()
    return rows
