# env_check.py — cross-platform checks for LearnFin dev env
import sys, subprocess, importlib, os, sqlite3, json, traceback

print("--- Python & venv ---")
print("python:", sys.executable, sys.version.splitlines()[0])

pkgs = ["fastapi","uvicorn","yfinance","pandas"]
print("\n--- Python packages ---")
for p in pkgs:
    spec = importlib.util.find_spec(p)
    print(f"{p:10} ->", "INSTALLED" if spec else "MISSING")
try:
    # attempt detailed version via import
    import fastapi, uvicorn, yfinance, pandas
    print("fastapi.__version__:", getattr(fastapi, "__version__", "unknown"))
    print("uvicorn.__version__:", getattr(uvicorn, "__version__", "unknown"))
    print("yfinance.__version__:", getattr(yfinance, "__version__", "unknown"))
    print("pandas.__version__:", pandas.__version__)
except Exception as e:
    print("Package import details error:", e)

print("\n--- yfinance quick test ---")
try:
    import yfinance as yf
    t = yf.Ticker("AAPL")
    hist = t.history(period="1d")
    print("AAPL history rows:", len(hist))
except Exception as e:
    print("yfinance fetch error:")
    traceback.print_exc()

print("\n--- SQLite DB check (learnfin.db) ---")
db = "learnfin.db"
print("db path exists:", os.path.exists(db))
if os.path.exists(db):
    try:
        conn = sqlite3.connect(db)
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cur.fetchall()
        print("tables:", tables)
        try:
            cur.execute("SELECT count(*) FROM symbols;")
            print("symbols count:", cur.fetchone()[0])
        except Exception as e:
            print("symbols table check:", e)
        conn.close()
    except Exception as e:
        print("sqlite error:", e)
else:
    print("learnfin.db not found at cwd:", os.getcwd())

print("\n--- uvicorn availability (shell) ---")
try:
    out = subprocess.run([sys.executable, "-m", "uvicorn", "--help"], capture_output=True, text=True)
    print("uvicorn module runnable, exitcode:", out.returncode)
except Exception as e:
    print("uvicorn run check error:", e)

print("\n--- Frontend: node & npm (if installed) ---")
def sh(cmd):
    try:
        out = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return out.returncode, out.stdout.strip(), out.stderr.strip()
    except Exception as e:
        return 1, "", str(e)

for cmd in (["node","--version"], ["npm","--version"]):
    rc, out, err = sh(" ".join(cmd))
    print(f"{cmd[0]:5} -> rc:{rc}, out:{out or err}")

# Optional: check react, tailwind, react-window presence in Frontend folder if path exists
frontend_paths = ["Frontend/Frontend", "frontend", "Frontend"]
found = False
for p in frontend_paths:
    if os.path.isdir(p):
        found = True
        print("\nFound frontend dir:", p)
        # try npm ls for three packages (may print a lot)
        rc, out, err = sh(f"cd {p} && npm ls react tailwindcss react-window --depth=0")
        print("npm ls rc:", rc)
        print(out[:1000] or err[:1000])
        break
if not found:
    print("No common frontend directory found in repo root. Check path and run npm checks manually.")

print("\n--- End of checks ---")
