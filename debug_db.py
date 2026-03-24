import sqlite3
import pprint

conn = sqlite3.connect('evoting.db')
cursor = conn.cursor()
try:
    cursor.execute('SELECT id, voter_id, name, photo_approved, face_trained, created_at FROM users ORDER BY id DESC LIMIT 20')
    rows = cursor.fetchall()
    pprint.pprint(rows)
finally:
    conn.close()
