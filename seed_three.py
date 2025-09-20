# seed_three.py — creates symbols table and inserts 3 NSE tickers
import sqlite3

conn = sqlite3.connect('learnfin.db')
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS symbols (
  symbol TEXT PRIMARY KEY,
  name TEXT,
  exchange TEXT
)
""")
sample = [
  ("RELIANCE.NS","Reliance Industries Limited","NSE"),
  ("TCS.NS","Tata Consultancy Services Ltd","NSE"),
  ("INFY.NS","Infosys Limited","NSE")
]
cur.executemany("INSERT OR IGNORE INTO symbols(symbol,name,exchange) VALUES (?,?,?)", sample)
conn.commit()
cur.execute("SELECT count(*) FROM symbols")
print('symbols count now:', cur.fetchone()[0])
cur.execute("SELECT symbol, name, exchange FROM symbols ORDER BY symbol LIMIT 10")
print('sample rows:')
for r in cur.fetchall():
    print(r)
conn.close()
