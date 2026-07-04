import sqlite3
from database.db_setup import DB_PATH


def add_equipment(name, category):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO equipment (name, category)
    VALUES (?, ?)
    """, (name, category))

    conn.commit()
    conn.close()


def list_equipment():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    SELECT e.id, e.name, e.category, e.status,
           r.name
    FROM equipment e
    LEFT JOIN resources r
    ON e.assigned_resource_id = r.id
    """)

    rows = cur.fetchall()
    conn.close()
    return rows


def assign_equipment(equipment_id, resource_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    UPDATE equipment
    SET status = 'assigned',
        assigned_resource_id = ?
    WHERE id = ?
    """, (resource_id, equipment_id))

    conn.commit()
    conn.close()
def list_available_equipment():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
    SELECT id, name, category
    FROM equipment
    WHERE status IS NULL OR status = 'available'
    """)

    rows = cur.fetchall()
    conn.close()
    return rows
