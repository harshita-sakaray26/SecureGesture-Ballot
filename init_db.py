import sqlite3

# Connect to your database file (creates it if not exists)
conn = sqlite3.connect('voting.db')
cursor = conn.cursor()

# Create users table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    gender TEXT,
    dob TEXT,
    address TEXT,
    state TEXT,
    district TEXT,
    constituency TEXT,
    face_data TEXT,
    election_type TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

print("✅ Table 'users' created successfully!")

# Create deleted_voters table
cursor.execute('''
CREATE TABLE IF NOT EXISTS deleted_voters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    voter_id TEXT,
    name TEXT NOT NULL,
    gender TEXT,
    dob TEXT,
    address TEXT,
    state TEXT,
    district TEXT,
    constituency TEXT,
    face_data TEXT,
    election_type TEXT,
    deletion_reason TEXT,
    deleted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_by TEXT,
    created_at TIMESTAMP
)
''')

print("✅ Table 'deleted_voters' created successfully!")

conn.commit()
conn.close()
