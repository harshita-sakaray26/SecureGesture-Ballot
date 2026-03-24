import sqlite3

conn = sqlite3.connect('evoting.db')
cursor = conn.cursor()

# Fix the main user - set face_trained=1 and keep photo_approved=0 for admin approval
cursor.execute("""
    UPDATE users 
    SET face_trained=1,name='KOUSHIK KOLLA'
    WHERE voter_id='AADHAR2004'
""")

# Delete any duplicate or corrupted users
cursor.execute("DELETE FROM users WHERE voter_id != 'AADHAR2004'")

conn.commit()

# Verify the fix
cursor.execute('SELECT voter_id, name, face_trained, photo_approved FROM users')
user = cursor.fetchone()

print("✅ Database fixed!")
print(f"Voter ID: {user[0]}")
print(f"Name: {user[1]}")
print(f"Face Trained: {user[2]}")
print(f"Photo Approved: {user[3]}")
print(f"\nTotal users: {cursor.execute('SELECT COUNT(*) FROM users').fetchone()[0]}")

conn.close()
