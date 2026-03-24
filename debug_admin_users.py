import sqlite3, os, pprint

conn = sqlite3.connect('evoting.db')
cursor = conn.cursor()

cursor.execute('SELECT voter_id, name, constituency, has_voted, photo_approved, face_trained FROM users')
rows = cursor.fetchall()

out = []
for r in rows:
    voter_id, name, constituency, has_voted, photo_approved, face_trained = r
    safe_name = name.replace(' ', '_') if name else ''
    photo_path = os.path.join('static', 'face_images', safe_name, '0.jpg')
    photo_exists = os.path.exists(photo_path)
    out.append((voter_id, name, safe_name, photo_exists, photo_approved, face_trained))

pprint.pprint(out)
conn.close()
