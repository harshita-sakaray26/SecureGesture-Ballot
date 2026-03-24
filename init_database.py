import sqlite3
import os
import argparse

def init_database(force_remove=False):
    # By default do NOT remove existing database; require explicit force flag.
    if force_remove and os.path.exists('evoting.db'):
        print('Removing existing evoting.db (forced)')
        os.remove('evoting.db')
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voter_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT,
            password TEXT NOT NULL,
            gender TEXT,
            dob TEXT,
            state TEXT,
            district TEXT,
            constituency TEXT,
            face_trained INTEGER DEFAULT 0,
            photo_approved INTEGER DEFAULT 0,
            has_voted INTEGER DEFAULT 0,
            language TEXT DEFAULT 'en',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Parties table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS parties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            symbol TEXT,
            leader TEXT,
            state TEXT,
            district TEXT,
            constituency TEXT
        )
    ''')
    
    # Votes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            party_id INTEGER,
            constituency TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (party_id) REFERENCES parties(id)
        )
    ''')
    
    # Results table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            party_id INTEGER,
            constituency TEXT,
            votes INTEGER DEFAULT 0,
            announced INTEGER DEFAULT 0,
            FOREIGN KEY (party_id) REFERENCES parties(id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Initialize the evoting database')
    parser.add_argument('--force', action='store_true', help='Remove existing evoting.db before creating new one')
    args = parser.parse_args()
    init_database(force_remove=args.force)