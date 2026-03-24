import sqlite3

def update_database():
    conn = sqlite3.connect('evoting.db')
    cursor = conn.cursor()
    
    # Check if deleted_voters table exists
    cursor.execute("""
        SELECT name 
        FROM sqlite_master 
        WHERE type='table' AND name='deleted_voters'
    """)
    
    if not cursor.fetchone():
        print("Creating deleted_voters table...")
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
    else:
        print("Updating deleted_voters table schema...")
        # Check if voter_id column needs to be changed from INTEGER to TEXT
        cursor.execute("PRAGMA table_info(deleted_voters)")
        columns = {col[1]: col[2] for col in cursor.fetchall()}
        
        if 'voter_id' in columns and columns['voter_id'] == 'INTEGER':
            # SQLite doesn't support ALTER COLUMN, so we need to recreate the table
            print("Converting voter_id column from INTEGER to TEXT...")
            cursor.execute('''
                CREATE TABLE deleted_voters_new (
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
            
            # Copy existing data, converting voter_id to TEXT
            cursor.execute('''
                INSERT INTO deleted_voters_new 
                SELECT id, CAST(voter_id AS TEXT), name, gender, dob, address, 
                       state, district, constituency, face_data, election_type,
                       deletion_reason, deleted_at, deleted_by, created_at
                FROM deleted_voters
            ''')
            
            # Drop old table and rename new one
            cursor.execute('DROP TABLE deleted_voters')
            cursor.execute('ALTER TABLE deleted_voters_new RENAME TO deleted_voters')
            print("✅ Table schema updated successfully!")
    
    conn.commit()
    conn.close()
    print("Database update completed!")

if __name__ == '__main__':
    update_database()