# check_yf_symbols.py
import sqlite3, time, csv, traceback
import yfinance as yf

DB = "learnfin.db"
OUT_SUCCESS = "yf_success.csv"
OUT_FAIL = "yf_failures.csv"
SLEEP_BETWEEN = 0.2   # small pause to be polite to Yahoo

def iter_symbols():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT symbol, name, exchange FROM symbols ORDER BY symbol")
    rows = cur.fetchall()
    conn.close()
    for r in rows:
        yield r[0], r[1], r[2]

def test_symbol(sym):
    """
    Return (ok:bool, reason:str).
    Uses single-ticker history() call to check availability.
    """
    try:
        t = yf.Ticker(sym)
        # try history with short timeout via download single-ticker
        df = t.history(period="1d")
        if df is None or df.empty:
            return False, "no-data"
        # got rows -> OK
        return True, ""
    except Exception as e:
        # capture message (YFPricesMissingError or timeout)
        msg = str(e)
        return False, msg

def main():
    succ = []
    fail = []
    for i, (sym, name, exch) in enumerate(iter_symbols(), start=1):
        try:
            ok, reason = test_symbol(sym)
        except Exception as e:
            ok, reason = False, f"exception:{e}"
        if ok:
            succ.append((sym, name, exch))
            print(f"[OK] {sym}")
        else:
            fail.append((sym, name, exch, reason))
            print(f"[FAIL] {sym} -> {reason}")
        time.sleep(SLEEP_BETWEEN)

    # write outputs
    with open(OUT_SUCCESS, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["symbol","name","exchange"])
        w.writerows(succ)
    with open(OUT_FAIL, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["symbol","name","exchange","reason"])
        w.writerows(fail)

    print("Done. success:", len(succ), "failures:", len(fail))
    print("Files:", OUT_SUCCESS, OUT_FAIL)

if __name__ == "__main__":
    main()
