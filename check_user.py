import sqlite3
import os

# Connect to database
conn = sqlite3.connect('evoting.db')
cursor = conn.cursor()

# Get user data
cursor.execute('SELECT voter_id, name, constituency, has_voted, photo_approved, face_trained FROM users WHERE voter_id="AADHAR2004"')
row = cursor.fetchone()

if row:
    voter_id, name, constituency, has_voted, photo_approved, face_trained = row
    print(f'Voter ID: {voter_id}')
    print(f'Name: {name}')
    print(f'Constituency: {constituency}')
    print(f'Has Voted: {has_voted}')
    print(f'Photo Approved: {photo_approved}') 
    print(f'Face Trained: {face_trained}')
    
    # Check photo path
    safe_name = name.replace(' ', '_')
    photo_path = os.path.join('static', 'face_images', safe_name, '0.jpg')
    print(f'\nSafe Name: {safe_name}')
    print(f'Photo Path: {photo_path}')
    print(f'Photo Exists: {os.path.exists(photo_path)}')
else:
    print('User not found')

conn.close()
