import sqlite3
import os

# Connect to database
conn = sqlite3.connect('evoting.db')
cursor = conn.cursor()

# Get all table names
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print("🗑️  Clearing all database tables...\n")

# Clear each table
for table in tables:
    table_name = table[0]
    if table_name != 'sqlite_sequence':  # Skip internal SQLite table
        cursor.execute(f"DELETE FROM {table_name}")
        count = cursor.rowcount
        print(f"  ✓ Cleared '{table_name}' - {count} rows deleted")

# Commit changes
conn.commit()
conn.close()

print("\n✅ Database cleared successfully!")
print("All user data, votes, parties, and deleted voters have been removed.")
