import sqlite3

# Connect to the database file
conn = sqlite3.connect("learnfin.db")
cursor = conn.cursor()

# Check what tables exist
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
print("Tables in DB:", cursor.fetchall())

# Try to fetch rows from users table
try:
    cursor.execute("SELECT * FROM users;")
    rows = cursor.fetchall()
    print("\nUsers in DB:")
    for row in rows:
        print(row)
except Exception as e:
    print("\nError reading users table:", e)

conn.close()
