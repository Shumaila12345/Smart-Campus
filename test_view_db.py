import sqlite3

conn = sqlite3.connect("database/smartcampus.db")
c = conn.cursor()

rows = c.execute("SELECT id, username, role FROM users").fetchall()

print(rows)

conn.close()
