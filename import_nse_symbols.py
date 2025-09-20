# import_nse_symbols.py
import argparse
import csv
import getpass
from pathlib import Path
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

def detect_columns(df):
    cols = {c.lower(): c for c in df.columns}
    # find symbol-like column
    symbol_col = None
    name_col = None
    for k, orig in cols.items():
        if k.startswith("symbol"):
            symbol_col = orig
        if "name" in k and name_col is None:
            name_col = orig
    # fallback guesses
    if symbol_col is None:
        for k, orig in cols.items():
            if "code" in k or "ticker" in k:
                symbol_col = orig
                break
    return symbol_col, name_col

def chunked(iterable, size=500):
    it = iter(iterable)
    while True:
        chunk = []
        try:
            for _ in range(size):
                chunk.append(next(it))
        except StopIteration:
            if chunk:
                yield chunk
            break
        yield chunk

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--file", "-f", required=True, help="Path to CSV (nse_equity.csv)")
    p.add_argument("--host", default="localhost")
    p.add_argument("--port", default="5432")
    p.add_argument("--db", default="learnfin")
    p.add_argument("--user", default="postgres")
    p.add_argument("--password", default=None, help="DB password (if omitted you'll be prompted)")
    p.add_argument("--batch", type=int, default=1000, help="Insert batch size")
    args = p.parse_args()

    csv_path = Path(args.file)
    if not csv_path.exists():
        print("File not found:", csv_path)
        return

    # read CSV (pandas will handle quoting/encoding)
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False, na_values=[""])
    if df.empty:
        print("CSV is empty")
        return

    symbol_col, name_col = detect_columns(df)
    if not symbol_col:
        print("Could not detect a SYMBOL column in CSV. Columns found:", df.columns.tolist())
        return
    if not name_col:
        # fallback: try second column
        possible = [c for c in df.columns if c != symbol_col]
        name_col = possible[0] if possible else None

    print("Using columns -> symbol:", symbol_col, "name:", name_col)

    # build rows
    rows = []
    for _, r in df.iterrows():
        sym = str(r.get(symbol_col, "")).strip()
        if sym == "":
            continue
        name = str(r.get(name_col, "")).strip() if name_col else ""
        # normalize: uppercase symbol
        sym = sym.upper()
        rows.append((sym, name))

    if not rows:
        print("No symbol rows extracted.")
        return

    # DB credentials (prompt if no password)
    password = args.password
    if not password:
        password = getpass.getpass(f"Postgres password for {args.user}@{args.host}:{args.port}/{args.db}: ")

    conn = None
    try:
        conn = psycopg2.connect(
            host=args.host, port=args.port, dbname=args.db, user=args.user, password=password
        )
        cur = conn.cursor()

        sql = """
        INSERT INTO symbols (symbol, name)
        VALUES %s
        ON CONFLICT (symbol) DO UPDATE SET name = EXCLUDED.name
        ;
        """

        inserted = 0
        for chunk in chunked(rows, size=args.batch):
            execute_values(cur, sql, chunk, template=None, page_size=args.batch)
            inserted += len(chunk)
            conn.commit()
            print(f"Inserted/Upserted {inserted} rows...", end="\r")

        print("\nDone. Total rows processed:", inserted)

    except Exception as e:
        print("DB error:", e)
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    main()
