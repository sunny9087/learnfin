# seed_india_symbols.py
import sqlite3, csv, os

DB = "learnfin.db"
FILES = [
    ("nse_equity.csv", "NSE"),
    ("bse_equity.csv", "BSE"),
]

conn = sqlite3.connect(DB)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS symbols (
    symbol TEXT PRIMARY KEY,
    name TEXT,
    exchange TEXT
)
""")

inserted = 0
for filename, exch in FILES:
    if not os.path.exists(filename):
        print(f"Skipping (not found): {filename}")
        continue
    print(f"Loading {filename} …")
    with open(filename, newline="", encoding="utf8") as f:
        reader = csv.reader(f)
        header = next(reader, None)  # skip header row
        for row in reader:
            if not row or not row[0].strip():
                continue
            symbol = row[0].strip()
            name = row[1].strip() if len(row) > 1 else None
            cur.execute(
                "INSERT OR IGNORE INTO symbols(symbol,name,exchange) VALUES (?,?,?)",
                (symbol, name, exch)
            )
            inserted += 1

conn.commit()
print("Inserted rows:", inserted)
cur.execute("SELECT count(*) FROM symbols")
print("Total symbols in DB:", cur.fetchone()[0])
conn.close()
