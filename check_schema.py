import sqlite3

conn = sqlite3.connect('evoting.db')
cursor = conn.cursor()

# Get the actual schema of deleted_voters table
cursor.execute("PRAGMA table_info(deleted_voters)")
columns = cursor.fetchall()

print("Deleted Voters Table Columns:")
for col in columns:
    print(f"  {col[1]} ({col[2]})")

conn.close()
