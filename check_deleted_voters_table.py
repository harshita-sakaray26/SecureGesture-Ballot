import sqlite3

conn = sqlite3.connect('evoting.db')
cursor = conn.cursor()

# Check if deleted_voters table exists
cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='deleted_voters'")
result = cursor.fetchone()

if result:
    print("Deleted Voters Table Schema:")
    print(result[0])
    print("\n")
    
    # Get sample data
    cursor.execute("SELECT * FROM deleted_voters LIMIT 3")
    rows = cursor.fetchall()
    print(f"Sample data ({len(rows)} rows):")
    for row in rows:
        print(row)
else:
    print("deleted_voters table does NOT exist")
    print("\nWe will need to create it!")

conn.close()
