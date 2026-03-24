import sqlite3

conn = sqlite3.connect('evoting.db')
cursor = conn.cursor()

# Check current state
cursor.execute('SELECT voter_id, name, face_trained, photo_approved FROM users')
users = cursor.fetchall()

print(f"Total users: {len(users)}\n")
for user in users:
    print(f"Voter ID: {user[0]}")
    print(f"Name: {user[1]}")
    print(f"Face Trained: {user[2]}")
    print(f"Photo Approved: {user[3]}")
    print()

conn.close()
