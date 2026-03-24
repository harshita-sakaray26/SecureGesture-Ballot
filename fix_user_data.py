import sqlite3

# Connect to database
conn = sqlite3.connect('evoting.db')
cursor = conn.cursor()

# Update the user's name to match the photo folder
cursor.execute("""
    UPDATE users 
    SET name='KOUSHIK KOLLA', face_trained=1 
    WHERE voter_id='AADHAR2004'
""")

conn.commit()

# Verify the update
cursor.execute('SELECT voter_id, name, face_trained, photo_approved FROM users')
print('Updated user data:')
for row in cursor.fetchall():
    print(f'ID: {row[0]}, Name: {row[1]}, Face Trained: {row[2]}, Photo Approved: {row[3]}')

conn.close()
print('\n✅ Database updated successfully!')
