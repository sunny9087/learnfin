# add_last_price_column.py
import sqlite3

DB = "learnfin.db"

conn = sqlite3.connect(DB)
cur = conn.cursor()

try:
    cur.execute("ALTER TABLE symbols ADD COLUMN last_price REAL")
    print("✅ Column last_price added.")
except Exception as e:
    print("ℹ️ Maybe column already exists:", e)

conn.commit()
conn.close()
