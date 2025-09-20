# update_last_prices.py
import sqlite3, time, traceback
import yfinance as yf

DB = "learnfin.db"

def fetch_last_price(symbol: str):
    try:
        t = yf.Ticker(symbol)
        df = t.history(period="1d", interval="1d")
        if df.empty:
            return None
        return float(df["Close"].iloc[-1])
    except Exception as e:
        print(f"[ERROR] {symbol}: {e}")
        return None

def main(limit: int = 50):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("SELECT symbol FROM symbols ORDER BY symbol LIMIT ?", (limit,))
    rows = cur.fetchall()

    for (sym,) in rows:
        price = fetch_last_price(sym)
        if price is not None:
            cur.execute("UPDATE symbols SET last_price=? WHERE symbol=?", (price, sym))
            print(f"[OK] {sym} -> {price}")
        else:
            print(f"[FAIL] {sym} -> no price")

        conn.commit()
        time.sleep(0.5)  # be gentle with Yahoo

    conn.close()
    print("✅ Update done.")

if __name__ == "__main__":
    main(limit=50)  # update 50 symbols first
