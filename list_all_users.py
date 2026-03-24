import sqlite3

conn = sqlite3.connect('evoting.db')
cursor = conn.cursor()

# Get ALL users
cursor.execute('SELECT voter_id, name, email, face_trained, photo_approved FROM users')
users = cursor.fetchall()

print(f"Total users in database: {len(users)}\n")
for i, user in enumerate(users, 1):
    print(f"User {i}:")
    print(f"  Voter ID: {user[0]}")
    print(f"  Name: {user[1]}")
    print(f"  Email: {user[2]}")
    print(f"  Face Trained: {user[3]}")
    print(f"  Photo Approved: {user[4]}")
    print()

conn.close()
