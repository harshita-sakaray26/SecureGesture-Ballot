import sqlite3

conn = sqlite3.connect('evoting.db')
cur = conn.cursor()

try:
    cur.execute("SELECT id, voter_id, name, photo_approved, face_trained, has_voted, created_at FROM users LIMIT 20")
    rows = cur.fetchall()
    print('Total users fetched (limit 20):', len(rows))
    for r in rows:
        print(r)
except Exception as e:
    print('Error reading users:', e)
finally:
    conn.close()
