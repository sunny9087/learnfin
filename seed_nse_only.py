# seed_nse_only.py — simple NSE-only seeder (safe and quick)
import sqlite3, csv, os, sys

DB = "learnfin.db"
NSE_CSV = "nse_equity.csv"

if not os.path.exists(NSE_CSV):
    print("nse_equity.csv not found in cwd:", os.getcwd())
    sys.exit(1)

conn = sqlite3.connect(DB)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS symbols (
    symbol TEXT PRIMARY KEY,
    name TEXT,
    exchange TEXT
)
""")
# wipe old data
cur.execute("DELETE FROM symbols")
conn.commit()

inserted = 0
with open(NSE_CSV, newline="", encoding="utf8", errors="ignore") as f:
    reader = csv.reader(f)
    header = next(reader, None)
    # try to detect a SYMBOL-like column
    header_upper = [h.strip().upper() if h else "" for h in (header or [])]
    symbol_col = None
    for name in ("SYMBOL","SC_CODE","TICKER"):
        if name in header_upper:
            symbol_col = header_upper.index(name)
            break
    name_col = None
    for name in ("NAME","SC_NAME","COMPANY","SCRIP_NAME"):
        if name in header_upper:
            name_col = header_upper.index(name)
            break

    for row in reader:
        if not row: 
            continue
        # pick symbol candidate
        symbol = None
        if symbol_col is not None and len(row) > symbol_col:
            symbol = row[symbol_col].strip()
        if not symbol:
            # fallback: pick first short uppercase-like column
            for c in row:
                s = str(c).strip()
                if s and len(s) <= 12 and any(ch.isalpha() for ch in s):
                    symbol = s
                    break
        if not symbol:
            continue
        # normalize: ensure .NS suffix for NSE tickers if not present
        s = symbol.upper()
        if "." not in s:
            s = s + ".NS"
        # name
        name_val = None
        if name_col is not None and len(row) > name_col:
            name_val = row[name_col].strip()
        elif len(row) > 1:
            name_val = row[1].strip()
        cur.execute("INSERT OR IGNORE INTO symbols(symbol,name,exchange) VALUES (?,?,?)", (s, name_val, "NSE"))
        inserted += 1

conn.commit()
print("Inserted (approx):", inserted)
cur.execute("SELECT count(*) FROM symbols")
print("Total symbols in DB:", cur.fetchone()[0])
conn.close()
