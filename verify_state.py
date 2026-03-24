import sqlite3
import os

conn = sqlite3.connect('evoting.db')
cursor = conn.cursor()

# Check user data
cursor.execute('SELECT voter_id, name, face_trained, photo_approved FROM users')
users = cursor.fetchall()

print("=== CURRENT DATABASE STATE ===")
print(f"Total users: {len(users)}")
for user in users:
    voter_id, name, face_trained, photo_approved = user
    print(f"\nVoter ID: {voter_id}")
    print(f"Name: {name}")
    print(f"Face Trained: {face_trained}")
    print(f"Photo Approved: {photo_approved}")
    
    # Check photo path
    safe_name = name.replace(' ', '_') if name else ''
    photo_path = os.path.join('static', 'face_images', safe_name, '0.jpg')
    photo_exists = os.path.exists(photo_path)
    print(f"Photo Path: {photo_path}")
    print(f"Photo Exists: {photo_exists}")

conn.close()
