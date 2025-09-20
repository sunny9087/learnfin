# ==========================================================
# STANDARD & TYPING
# ==========================================================
import csv
import math
import random
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path as FsPath
from typing import Optional, List
from datetime import datetime, timedelta, timezone
import sqlite3
import time
import threading
import os

# ==========================================================
# THIRD-PARTY
# ==========================================================
import numpy as np
import pandas as pd
import yfinance as yf
from fastapi import (
    FastAPI, HTTPException, Depends, status, Query, Response, Path as FPath
)
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import or_, text
from jose import jwt, JWTError
from passlib.context import CryptContext

# ==========================================================
# PROJECT IMPORTS
# ==========================================================
from database import Base, engine, get_db, SessionLocal
from models import User, TradingAccount, Asset, Transaction
from schemas import (
    UserCreate, UserResponse, UserUpdate,
    TradingAccountOut, DepositRequest, WithdrawRequest,
    AssetOut, BuyRequest, TransactionOut, TradeType,
    AccountSummaryOut
)
from service import update_user as svc_update_user, delete_user as svc_delete_user
from providers import get_price
from fundamentals.basic import router as fundamentals_router
from prices.routes import router as prices_router
from indicators.routes import router as indicators_router
from charts.routes import router as charts_router
from prices.yahoo import YahooPriceProvider

# ==========================================================
# APP INIT
# ==========================================================
Base.metadata.create_all(bind=engine)

app = FastAPI(title="LearnFin — Users & Trading API")
auth = HTTPBearer()
price_provider = YahooPriceProvider()

# ---------- Middleware ----------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Routers ----------
app.include_router(fundamentals_router)
app.include_router(prices_router)
app.include_router(indicators_router)
app.include_router(charts_router)

# ==========================================================
# AUTH SECTION
# ==========================================================
SECRET_KEY = os.environ.get("SECRET_KEY", "super-secret-change-me")  # replace in prod
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 1 day

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class RegisterIn(BaseModel):
    name: str
    email: EmailStr
    password: str

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

# helpers
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "iat": now})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# ---------- REGISTER ----------
@app.post("/auth/register", response_model=TokenOut)
@app.post("/api/auth/register", response_model=TokenOut)
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(
        name=payload.name,
        email=payload.email,
        hashed_password=hash_password(payload.password),
    )
    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Could not create user")
    db.refresh(new_user)

    token = create_access_token({"user_id": new_user.id, "email": new_user.email})
    return {"access_token": token, "token_type": "bearer"}

# ---------- LOGIN ----------
@app.post("/auth/login", response_model=TokenOut)
@app.post("/api/auth/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, getattr(user, "hashed_password", "")):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"user_id": user.id, "email": user.email})
    return {"access_token": token, "token_type": "bearer"}

# ---------- CURRENT USER ----------
def get_current_user(creds: HTTPAuthorizationCredentials = Depends(auth), db: Session = Depends(get_db)):
    token = creds.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("user_id")
        email: str = payload.get("email")
        if user_id is None or email is None:
            raise HTTPException(status_code=401, detail="Invalid token payload")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = db.query(User).filter(User.id == user_id, User.email == email).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return {"id": user.id, "name": user.name, "email": user.email}

@app.get("/auth/me")
@app.get("/api/auth/me")
def read_me(user=Depends(get_current_user)):
    return user

# ==========================================================
# PREDICTIONS SECTION
# ==========================================================
class Prediction(BaseModel):
    symbol: str
    direction: str
    confidence: float
    target: float | None = None
    model: str = "mock-v1"
    recent_prices: Optional[List[float]] = None

class PredictionOut(BaseModel):
    symbol: str
    direction: str
    confidence: float
    target: float
    model: str
    recent_prices: Optional[List[float]] = None

BASE_SYMBOLS = [
    "NIFTY", "BANKNIFTY", "RELIANCE", "TCS", "INFY", "HDFC", "ICICI", "LT", "SBIN",
    "ITC", "HINDUNILVR", "AXISBANK", "MARUTI", "BHARTIARTL", "ONGC", "TITAN",
    "WIPRO", "TECHM", "ADANIENT", "DRREDDY","POWERGRID","NTPC","SUNPHARMA","UPL",
    "LAURUSLABS","COALINDIA","BRITANNIA","HCLTECH","EICHERMOT","M&M","DIVISLAB",
    "ZOMATO","BIOCON"
]


def make_mock_prediction(symbol):
    base = random.random()
    direction = "up" if base > 0.45 else "down"
    confidence = round(0.5 + random.random() * 0.45, 2)
    base_price = {"NIFTY": 23800, "BANKNIFTY": 51300}.get(symbol, round(100 + random.random() * 10000, 2))
    pct = (0.5 + random.random() * 3.5) / 100.0
    target = round(base_price * (1 + pct if direction == "up" else 1 - pct), 2)
    recent_prices = [round(base_price * (1 + (random.random()-0.5)/200),2) for _ in range(8)]
    return {"symbol": symbol, "direction": direction, "confidence": confidence, "target": target, "model": "mock-v1", "recent_prices": recent_prices}

@app.get("/api/predictions", response_model=List[PredictionOut])
def api_predictions(
    symbol: Optional[str] = Query(None),
    limit: int = Query(9, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    pool = BASE_SYMBOLS + [f"TICKER{i}" for i in range(1, 51)]
    if symbol:
        symbol_up = symbol.strip().upper()
        pool = [s for s in pool if symbol_up in s.upper()]
    slice_symbols = pool[offset: offset + limit]
    return [make_mock_prediction(s) for s in slice_symbols]

# ==========================================================
# STOCKS SECTION
# ==========================================================
# Config
LEARNFIN_DB = "learnfin.db"
CACHE_TTL = 30
BATCH_SIZE = 50        # safer default for ~2k tickers
REFRESH_INTERVAL = 10  # seconds between batches

# in-memory cache and list
price_cache: dict = {}       # symbol -> (price_or_None, timestamp)
symbols_list: list = []      # list of {"symbol","name","exchange"}

# -------------------------
# Price fetch helper (retry + conservative settings)
# -------------------------
import traceback

def fetch_prices_with_retry(tickers: list, max_retries: int = 3, base_delay: float = 1.0, timeout_seconds: int = 30):
    """
    Fetch prices for a list of tickers with retries. Returns yfinance download result or None.
    Use threads=False to reduce concurrent connections.
    """
    if not tickers:
        return None
    for attempt in range(1, max_retries + 1):
        try:
            data = yf.download(
                tickers=" ".join(tickers),
                period="1d",
                interval="1m",
                group_by="ticker",
                threads=False,   # less aggressive
                progress=False,
                auto_adjust=False,
                timeout=timeout_seconds
            )
            return data
        except Exception as e:
            print(f"[fetch_prices_with_retry] attempt {attempt} failed for {len(tickers)} tickers: {e}")
            if attempt < max_retries:
                delay = base_delay * (2 ** (attempt - 1))
                time.sleep(delay)
            else:
                traceback.print_exc()
                return None

# --- Start replacement: SQLAlchemy-backed symbols loader ---

from database import engine  # already present in your project

from database import SessionLocal

def load_symbols_from_db():
    global symbols_list
    db = SessionLocal()
    try:
        rows = db.execute(text("SELECT symbol, name FROM symbols")).fetchall()
        symbols_list = [{"symbol": r[0], "name": r[1], "exchange": "NSE"} for r in rows]
        print(f"✅ Loaded {len(symbols_list)} symbols from PostgreSQL")
    finally:
        db.close()

# --- End replacement ---

@app.on_event("startup")
def _startup_load_symbols_and_refresher():
    # Load symbols into memory — if it fails, the server still starts.
    try:
        load_symbols_from_db()
        print(f"✅ Loaded {len(symbols_list)} symbols from PostgreSQL")
    except Exception as e:
        print("[startup] load_symbols_from_db failed:", e)

    # Start the background refresher in a daemon thread only if not disabled
    if os.getenv("DISABLE_PRICE_REFRESH", "0") not in ("1", "true", "True"):
        t = threading.Thread(target=_background_price_refresher, daemon=True)
        t.start()
    else:
        print("[startup] Price refresher disabled via DISABLE_PRICE_REFRESH")



class StockItem(BaseModel):
    symbol: str
    name: Optional[str] = None
    exchange: Optional[str] = None
    price: Optional[float] = None

class StocksPage(BaseModel):
    page: int
    size: int
    total_symbols: int      # total rows in DB
    total_with_prices: int  # how many currently have prices
    items: list[StockItem]

@app.get("/stocks", response_model=StocksPage)
def get_stocks(page: int = Query(1, ge=1), size: int = Query(100, ge=1, le=500)):
    # ensure symbols are loaded
    if not symbols_list:
        load_symbols_from_db()

    total_symbols = len(symbols_list)

    # --- read persisted last_price from Postgres (via SQLAlchemy engine) ---
    last_price_map = {}
    try:
        with engine.connect() as conn:
            q = text("SELECT symbol, last_price FROM symbols")
            rows = conn.execute(q).fetchall()
            last_price_map = {r[0]: r[1] for r in rows if r and r[1] is not None}
    except Exception as e:
        print("[get_stocks] failed to load last_price from DB:", e)
        last_price_map = {}

    # count how many symbols have a price either cached (fresh) or stored (last_price)
    now = time.time()
    total_with_prices = 0
    for s in symbols_list:
        sym = s["symbol"]
        cached = price_cache.get(sym)
        if cached and (now - cached[1]) <= CACHE_TTL and cached[0] is not None:
            total_with_prices += 1
        elif sym in last_price_map:
            total_with_prices += 1

    # pagination
    start = (page - 1) * size
    end = start + size
    page_items = symbols_list[start:end]

    to_fetch = []
    results = []
    for it in page_items:
        sym = it["symbol"]
        cached = price_cache.get(sym)
        if cached and (now - cached[1]) <= CACHE_TTL:
            price = cached[0]
        else:
            price = None
            to_fetch.append(sym)
        results.append({
            "symbol": sym,
            "name": it.get("name"),
            "exchange": it.get("exchange"),
            "price": price,
            "last_price": last_price_map.get(sym)
        })

    # fetch missing prices
    if to_fetch:
        fetchable = [s for s in to_fetch if not (s is None or str(s).strip().isdigit())]
        skipped = [s for s in to_fetch if s is None or str(s).strip().isdigit()]
        if skipped:
            ts = time.time()
            for s in skipped:
                price_cache[s] = (None, ts)

        if fetchable:
            data = fetch_prices_with_retry(fetchable, max_retries=3, base_delay=1.0, timeout_seconds=30)
            ts = time.time()
            if data is None:
                for s in fetchable:
                    price_cache[s] = (None, ts)
            else:
                for s in fetchable:
                    try:
                        last_close = None
                        if isinstance(data, dict) and s in data:
                            df = data[s]
                            if not df.empty and "Close" in df.columns:
                                last_close = df["Close"].iloc[-1]
                        elif isinstance(data, pd.DataFrame):
                            cols = data.columns
                            if getattr(cols, "nlevels", 1) >= 2:
                                key = (s, "Close")
                                if key in cols:
                                    last_close = data[key].iloc[-1]
                            elif "Close" in cols:
                                last_close = data["Close"].iloc[-1]

                        # sanitize and store in cache
                        if last_close is None:
                            price_val = None
                        else:
                            price_val = float(last_close)
                            if math.isnan(price_val) or math.isinf(price_val):
                                price_val = None

                        price_cache[s] = (price_val, ts)

                        # persist last_price into DB for fallback (only when we have valid price)
                        if price_val is not None:
                            try:
                                with engine.begin() as conn:
                                    conn.execute(
                                        text("UPDATE symbols SET last_price = :p WHERE symbol = :s"),
                                        {"p": price_val, "s": s}
                                    )
                            except Exception:
                                pass

                    except Exception:
                        price_cache[s] = (None, ts)

    # attach prices (always include rows; price may be None)
    final_results = []
    for r in results:
        cached = price_cache.get(r["symbol"])
        price = cached[0] if cached else None
        if price is None:
            price = r.get("last_price")

        # sanitize NaN/inf
        if isinstance(price, (int, float)) and (math.isnan(price) or math.isinf(price)):
            price = None

        final_results.append({
            "symbol": r["symbol"],
            "name": r["name"],
            "exchange": r["exchange"],
            "price": float(price) if price is not None else None
        })

    return {
        "page": page,
        "size": size,
        "total": total_symbols,
        "total_with_prices": total_with_prices,
        "items": final_results
    }

# Put this near other helper functions in main.py
def _safe_extract_last_close_from_data(data, s):
    """Return a float last_close or None from fetch result `data` for symbol s."""
    try:
        if isinstance(data, dict) and s in data:
            df = data[s]
            if hasattr(df, "empty") and not df.empty and "Close" in df.columns:
                return df["Close"].iloc[-1]
        elif hasattr(data, "columns"):
            cols = data.columns
            # multiindex check
            if getattr(cols, "nlevels", 1) >= 2:
                key = (s, "Close")
                if key in cols:
                    return data[key].iloc[-1]
            elif "Close" in cols:
                return data["Close"].iloc[-1]
    except Exception:
        return None
    return None

def _background_price_refresher():
    """
    Robust background thread:
    - Skips running if DISABLE_PRICE_REFRESH is set (environment).
    - Sleeps an initial delay to avoid hitting network on fast restarts.
    - Uses exponential backoff on network failures (not on every symbol failure).
    - Never raises to the main thread (exceptions are caught and logged).
    - Writes last_price into DB for fallback (if available).
    """
    # env flag to quickly disable the refresher
    if os.getenv("DISABLE_PRICE_REFRESH", "0") in ("1", "true", "True"):
        print("[refresher] DISABLED by DISABLE_PRICE_REFRESH")
        return

    # small randomized startup delay to avoid many clients hitting provider at same time
    initial_delay = float(os.getenv("PRICE_REFRESH_INITIAL_DELAY", "3.0"))
    time.sleep(initial_delay + random.random() * 2.0)

    idx = 0
    max_backoff = 300  # seconds
    backoff = 1.0
    while True:
        try:
            if not symbols_list:
                load_symbols_from_db()
            if not symbols_list:
                time.sleep(30)
                continue

            # build batch of symbols
            batch = []
            for _ in range(BATCH_SIZE):
                batch.append(symbols_list[idx % len(symbols_list)]["symbol"])
                idx += 1

            # remove clearly non-fetchable values
            fetchable = [s for s in batch if s and not str(s).strip().isdigit()]

            if not fetchable:
                # nothing to fetch - wait and continue
                time.sleep(REFRESH_INTERVAL)
                continue

            # call the existing fetcher but wrapped to handle network exceptions
            try:
                data = fetch_prices_with_retry(fetchable, max_retries=2, base_delay=1.0, timeout_seconds=30)
            except Exception as e:
                # network-level failure — log and backoff
                print(f"[refresher] network error fetching batch (will backoff): {e}")
                time.sleep(min(backoff, max_backoff))
                backoff = min(max_backoff, backoff * 2.0 + random.random())
                continue

            # successful call -> reset backoff
            backoff = 1.0
            ts = time.time()

            # persist results and update in-memory cache
            # Use engine (SQLAlchemy) or raw DB connection depending on your codebase.
            # We'll try SQLAlchemy engine first; fallback to sqlite-like db_conn_raw() if present.
            conn = None
            use_sqlalchemy = False
            try:
                # prefer SQLAlchemy engine if available
                from database import engine  # local import to avoid top-level issues
                use_sqlalchemy = True
            except Exception:
                use_sqlalchemy = False

            if use_sqlalchemy:
                with engine.begin() as connection:
                    for s in fetchable:
                        try:
                            last_close = _safe_extract_last_close_from_data(data, s)
                            price_val = None
                            if last_close is not None:
                                try:
                                    price_val = float(last_close)
                                    if math.isnan(price_val) or math.isinf(price_val):
                                        price_val = None
                                except Exception:
                                    price_val = None
                            price_cache[s] = (price_val, ts)

                            # update DB last_price if available
                            if price_val is not None:
                                connection.execute(
                                    text("UPDATE symbols SET last_price = :p WHERE symbol = :s"),
                                    {"p": price_val, "s": s}
                                )
                        except Exception as e:
                            price_cache[s] = (None, ts)
            else:
                # fallback raw sqlite-style connection (if you have db_conn_raw())
                try:
                    conn = db_conn_raw()
                    cur = conn.cursor()
                    for s in fetchable:
                        try:
                            last_close = _safe_extract_last_close_from_data(data, s)
                            price_val = None
                            if last_close is not None:
                                try:
                                    price_val = float(last_close)
                                    if math.isnan(price_val) or math.isinf(price_val):
                                        price_val = None
                                except Exception:
                                    price_val = None
                            price_cache[s] = (price_val, ts)
                            if price_val is not None:
                                try:
                                    cur.execute("UPDATE symbols SET last_price = ? WHERE symbol = ?", (price_val, s))
                                except Exception:
                                    pass
                        except Exception:
                            price_cache[s] = (None, ts)
                    if conn:
                        conn.commit()
                except Exception:
                    # if DB fallback fails, still keep price_cache updated
                    pass
                finally:
                    if conn:
                        conn.close()
        except Exception as e:
            # catch-all — do not let the background thread crash the server
            print("[refresher] unexpected error:", repr(e))
        # normal sleep between batches
        time.sleep(REFRESH_INTERVAL)



def _extract_last_close_from_yf(data, ticker):
    """
    Robustly extract last close price from yfinance download result for `ticker`.
    Handles: dict (per-ticker DataFrames), DataFrame with MultiIndex columns, or plain DataFrame.
    """
    try:
        # dict form
        if isinstance(data, dict):
            df = data.get(ticker)
            if df is not None and not df.empty and "Close" in df.columns:
                return float(df["Close"].iloc[-1])
    except Exception:
        pass

    try:
        # DataFrame form
        if isinstance(data, pd.DataFrame):
            cols = data.columns
            if getattr(cols, "nlevels", 1) >= 2:  # MultiIndex columns
                key = (ticker, "Close")
                if key in cols:
                    return float(data[key].iloc[-1])
            if "Close" in cols:  # single-level columns
                return float(data["Close"].iloc[-1])
    except Exception:
        pass

    raise ValueError(f"No close price found for {ticker}")

# ==========================================================
# HELPER FUNCTIONS
# ==========================================================
def _round_numbers(data, digits: int = 2):
    if isinstance(data, dict):
        return {k: round(v, digits) if isinstance(v, (int, float)) else v for k, v in data.items()}
    elif isinstance(data, list):
        return [_round_numbers(item, digits) for item in data]
    return data

def round_numbers(obj, decimals: int):
    if obj is None: return None
    if isinstance(obj, (float, np.floating)): return round(obj, decimals)
    if isinstance(obj, (int, str, bool)): return obj
    if isinstance(obj, pd.Series): return obj.round(decimals).fillna(value=None).tolist()
    if isinstance(obj, pd.DataFrame): return {col: obj[col].round(decimals).fillna(value=None).tolist() for col in obj.columns}
    if isinstance(obj, list): return [round_numbers(x, decimals) for x in obj]
    if isinstance(obj, tuple): return tuple(round_numbers(x, decimals) for x in obj)
    if isinstance(obj, dict): return {k: round_numbers(v, decimals) for k, v in obj.items()}
    return obj

# ==========================================================
# INDICATOR FUNCTIONS
# ==========================================================
def sma(series, length=20): return series.rolling(window=length).mean()
def ema(series, length=20): return series.ewm(span=length, adjust=False).mean()
def macd_calc(series, fast=12, slow=26, signal=9):
    ema_fast, ema_slow = ema(series, fast), ema(series, slow)
    macd_line = ema_fast - ema_slow
    signal_line = ema(macd_line, signal)
    hist = macd_line - signal_line
    return pd.DataFrame({"MACD": macd_line, "MACD_signal": signal_line, "MACD_hist": hist})
def rsi_calc(series, length=14):
    delta = series.diff()
    gain, loss = delta.clip(lower=0), -delta.clip(upper=0)
    avg_gain, avg_loss = gain.rolling(length).mean(), loss.rolling(length).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))
def momentum_calc(series, length=10): return series.diff(length)
def roc_calc(series, length=12): return series.pct_change(periods=length) * 100
def williams_r_calc(high, low, close, length=14):
    highest_high, lowest_low = high.rolling(length).max(), low.rolling(length).min()
    return (highest_high - close) / (highest_high - lowest_low) * -100
def cci_calc(high, low, close, length=20):
    tp = (high + low + close) / 3
    sma_tp = tp.rolling(length).mean()
    mad = (tp - sma_tp).abs().rolling(length).mean()
    return (tp - sma_tp) / (0.015 * mad)
def stochastic_calc(high, low, close, length=14, smooth_k=3, smooth_d=3):
    lowest_low, highest_high = low.rolling(length).min(), high.rolling(length).max()
    k = ((close - lowest_low) / (highest_high - lowest_low)) * 100
    d = k.rolling(smooth_d).mean()
    return pd.DataFrame({"StochK": k.rolling(smooth_k).mean(), "StochD": d})
def bollinger_bands_calc(series, length=20, num_std=2):
    sma_ = sma(series, length)
    std = series.rolling(length).std()
    return pd.DataFrame({"BB_upper": sma_ + num_std * std, "BB_middle": sma_, "BB_lower": sma_ - num_std * std})
def atr_calc(high, low, close, length=14):
    tr = pd.concat([high - low,(high - close.shift()).abs(),(low - close.shift()).abs()], axis=1).max(axis=1)
    return tr.rolling(length).mean()
def donchian_calc(high, low, length=20):
    upper, lower = high.rolling(window=length).max(), low.rolling(window=length).min()
    return pd.DataFrame({"Donchian_upper": upper, "Donchian_middle": (upper+lower)/2, "Donchian_lower": lower})
def obv_calc(close, volume):
    direction = np.sign(close.diff()).fillna(0)
    return (direction * volume).cumsum()
def mfi_calc(high, low, close, volume, length=14):
    tp = (high + low + close) / 3
    mf = tp * volume
    pos_mf = np.where(tp > tp.shift(), mf, 0)
    neg_mf = np.where(tp < tp.shift(), mf, 0)
    pos_mf_sum = pd.Series(pos_mf).rolling(length).sum()
    neg_mf_sum = pd.Series(neg_mf).rolling(length).sum()
    mfr = pos_mf_sum / neg_mf_sum
    return 100 - (100 / (1 + mfr))
def vwap_calc(high, low, close, volume):
    typical_price = (high + low + close) / 3
    return (typical_price * volume).cumsum() / volume.cumsum()
def adx_calc(high, low, close, length=14):
    tr = pd.concat([high-low,(high-close.shift()).abs(),(low-close.shift()).abs()],axis=1).max(axis=1)
    plus_dm = np.where((high.diff()>low.diff())&(high.diff()>0), high.diff(), 0)
    minus_dm = np.where((low.diff()>high.diff())&(low.diff()>0), low.diff(), 0)
    plus_di = 100 * (pd.Series(plus_dm).rolling(length).mean()/tr.rolling(length).mean())
    minus_di = 100 * (pd.Series(minus_dm).rolling(length).mean()/tr.rolling(length).mean())
    dx = 100 * abs(plus_di - minus_di)/(plus_di+minus_di)
    return pd.DataFrame({"ADX": dx.rolling(length).mean(),"DI+": plus_di,"DI-": minus_di})
def cmf_calc(high, low, close, volume, length=20):
    mf_multiplier = ((close - low) - (high - close)) / (high - low)
    mf_volume = mf_multiplier * volume
    return mf_volume.rolling(length).sum()/volume.rolling(length).sum()


# ---------- Home ----------
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    return """
    <!doctype html><html><head><meta charset="utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1" />
    <title>LearnFin API</title>
    <style>
      body { font-family: system-ui, -apple-system, Segoe UI, Roboto, Arial; margin: 40px; }
      .card { max-width: 720px; border: 1px solid #e5e7eb; border-radius: 14px; padding: 24px; box-shadow: 0 1px 8px rgba(0,0,0,0.06); }
      h1 { margin: 0 0 12px; font-size: 28px; }
      .links a { display:inline-block; margin: 8px 12px 0 0; text-decoration:none; padding:8px 12px; border-radius:10px; border:1px solid #e5e7eb;}
      .muted { color:#6b7280; font-size:14px; }
      code { background:#f3f4f6; padding:2px 6px; border-radius:6px; }
    </style></head><body>
      <div class="card">
        <h1>👋 Welcome to LearnFin API</h1>
        <div class="links">
          <a href="/docs">Swagger Docs</a>
          <a href="/redoc">ReDoc</a>
          <a href="/health">Health</a>
          <a href="/health/trading">Health Trading</a>
          <a href="/users">List Users</a>
        </div>
      </div>
    </body></html>
    """

# ---------- Health ----------
@app.get("/health")
def health():
    return {"ok": True}

@app.get("/mock_price/{symbol}")
def mock_price(symbol: str):
    return {
        "symbol": symbol.upper(),
        "price": get_price(symbol),
        "ohlcv_sample": get_ohlcv(symbol, days=5)  # only last 5 days for preview
    }

@app.get("/health/trading")
def health_trading(db: Session = Depends(get_db)):
    try:
        # detect dialect (sqlite / postgresql / mysql ...)
        engine_name = db.bind.dialect.name  

        if engine_name == "sqlite":
            rows = db.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
            tables = [r[0] for r in rows]
        elif engine_name == "postgresql":
            rows = db.execute(text("SELECT tablename FROM pg_tables WHERE schemaname='public'"))
            tables = [r[0] for r in rows]
        else:
            # generic fallback
            rows = db.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema='public'"))
            tables = [r[0] for r in rows]

        return {"engine": engine_name, "tables": tables}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB health check failed: {str(e)}")


# ---------- Users ----------
def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.scalar(select(User).where(User.email == email))

@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED, tags=["Users"])
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    email = str(payload.email).lower()
    if get_user_by_email(db, email):
        raise HTTPException(status_code=409, detail="Email already exists")

    try:
        u = User(name=payload.name.strip(), email=email)
        db.add(u)
        db.commit()
        db.refresh(u)
        return u
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already exists")

@app.get("/users", response_model=List[UserResponse], tags=["Users"])
def list_users(
    q: Optional[str] = Query(None), 
    limit: int = Query(10, ge=1, le=100), 
    offset: int = Query(0, ge=0), 
    response: Response = None, 
    db: Session = Depends(get_db)
):
    conditions = []
    if q:
        pattern = f"%{q.strip()}%"
        conditions.append(or_(User.name.ilike(pattern), User.email.ilike(pattern)))

    total_stmt = select(func.count()).select_from(User)
    if conditions:
        total_stmt = total_stmt.where(*conditions)
    total = db.scalar(total_stmt)

    stmt = select(User)
    if conditions:
        stmt = stmt.where(*conditions)
    stmt = stmt.order_by(User.id.asc()).limit(limit).offset(offset)
    items = db.scalars(stmt).all()
    response.headers["X-Total-Count"] = str(total)
    return items

@app.get("/users/{user_id}", response_model=UserResponse, tags=["Users"])
def get_user_by_id(user_id: int = FPath(..., ge=1), db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/users/{user_id}", response_model=UserResponse, tags=["Users"])
def update_user_route(user_id: int, payload: UserUpdate, db: Session = Depends(get_db)):
    return svc_update_user(db, user_id, payload)

@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Users"])
def delete_user_route(user_id: int, db: Session = Depends(get_db)):
    svc_delete_user(db, user_id)
    return

# ---------- Trading Endpoints ----------
@app.post("/users/{user_id}/accounts", response_model=TradingAccountOut, status_code=201, tags=["Trading"])
def create_trading_account(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    existing = db.execute(
        select(TradingAccount).where(TradingAccount.user_id == user_id)
    ).scalar_one_or_none()
    if existing:
        return existing

    account = TradingAccount(user_id=user_id)
    db.add(account)
    db.commit()
    db.refresh(account)
    return account

@app.post("/accounts/{account_id}/deposit", tags=["Trading"])
def deposit_cash(account_id: int, payload: DepositRequest, db: Session = Depends(get_db)):
    account = db.get(TradingAccount, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    account.cash_balance += payload.amount
    db.commit()
    db.refresh(account)
    return {"account_id": account.id, "new_balance": account.cash_balance}

@app.post("/accounts/{account_id}/withdraw", tags=["Trading"])
def withdraw_cash(account_id: int, payload: WithdrawRequest, db: Session = Depends(get_db)):
    account = db.get(TradingAccount, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    if payload.amount > account.cash_balance:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    account.cash_balance -= payload.amount
    db.commit()
    db.refresh(account)
    return {"account_id": account.id, "new_balance": account.cash_balance}

@app.get("/accounts/{account_id}", response_model=TradingAccountOut, tags=["Trading"])
def get_account_details(account_id: int, db: Session = Depends(get_db)):
    account = db.get(TradingAccount, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account

@app.post("/assets/seed", response_model=list[AssetOut], tags=["Trading"])
def seed_assets(db: Session = Depends(get_db)):
    seeds = [
        {"symbol": "INFY", "name": "Infosys", "last_price": 1600.0},
        {"symbol": "TCS",  "name": "Tata Consultancy Services", "last_price": 3800.0},
        {"symbol": "AAPL", "name": "Apple Inc.", "last_price": 190.0},
        {"symbol": "TSLA", "name": "Tesla, Inc.", "last_price": 230.0},
    ]

    existing_symbols = {s for (s,) in db.execute(select(Asset.symbol)).all()}
    created_or_existing: list[Asset] = []
    for it in seeds:
        if it["symbol"] in existing_symbols:
            a = db.scalar(select(Asset).where(Asset.symbol == it["symbol"]))
        else:
            a = Asset(**it)
            db.add(a)
        created_or_existing.append(a)

    db.commit()
    for a in created_or_existing:
        db.refresh(a)

    return created_or_existing

@app.post("/accounts/{account_id}/buy", tags=["Trading"])
def buy_asset(account_id: int, payload: BuyRequest, db: Session = Depends(get_db)):
    account = db.get(TradingAccount, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    symbol = payload.symbol.strip().upper()
    asset = db.scalar(select(Asset).where(Asset.symbol == symbol))
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    price = get_price(symbol)
    qty = int(payload.quantity)
    total_cost = price * qty
    if total_cost > account.cash_balance:
        raise HTTPException(status_code=400, detail="Insufficient cash")

    account.cash_balance -= total_cost
    tx = Transaction(
        account_id=account.id,
        asset_id=asset.id,
        trade_type=TradeType.BUY.value,
        quantity=qty,
        price_at_trade=price,
    )
    db.add(tx)
    db.commit()
    db.refresh(account)
    db.refresh(tx)

    return {
        "account_id": account.id,
        "symbol": asset.symbol,
        "quantity": qty,
        "price": price,
        "total_spent": total_cost,
        "new_cash_balance": account.cash_balance,
        "transaction_id": tx.id,
    }

@app.post("/accounts/{account_id}/sell", tags=["Trading"])
def sell_asset(account_id: int, payload: BuyRequest, db: Session = Depends(get_db)):
    account = db.get(TradingAccount, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # ✅ Normalize symbol (default NSE)
    symbol = normalize_symbol(payload.asset_symbol, exchange="NSE")

    asset = db.scalar(select(Asset).where(Asset.symbol == symbol))
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    qty_to_sell = int(payload.quantity)

    # Calculate held quantity
    stmt = select(Transaction).where(Transaction.account_id == account_id, Transaction.asset_id == asset.id)
    txs = db.execute(stmt).scalars().all()

    held_qty = 0
    for tx in txs:
        if tx.trade_type == "BUY":
            held_qty += tx.quantity
        elif tx.trade_type == "SELL":
            held_qty -= tx.quantity

    if qty_to_sell > held_qty:
        raise HTTPException(status_code=400, detail="Not enough quantity to sell")

    # ✅ Fetch live price from Yahoo
    try:
        live_price_data = price_provider.get_price(symbol)
        price = live_price_data["price"]
    except Exception:
        # fallback: just use last trade price if Yahoo fails
        price = txs[-1].price_at_trade if txs else 0

    total_gain = price * qty_to_sell
    account.cash_balance += total_gain

    # Save transaction
    tx = Transaction(
        account_id=account.id,
        asset_id=asset.id,
        trade_type=TradeType.SELL.value,
        quantity=qty_to_sell,
        price_at_trade=price,
    )
    db.add(tx)
    db.commit()
    db.refresh(account)
    db.refresh(tx)

    return {
        "account_id": account.id,
        "symbol": asset.symbol,
        "quantity_sold": qty_to_sell,
        "price": round(price, 2),
        "total_received": round(total_gain, 2),
        "new_cash_balance": round(account.cash_balance, 2),
        "transaction_id": tx.id,
    }


@app.get("/accounts/{account_id}/transactions", response_model=list[TransactionOut], tags=["Trading"])
def list_transactions(
    account_id: int = FPath(..., ge=1),  # ✅ fixed
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    account = db.get(TradingAccount, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    stmt = (
        select(Transaction)
        .where(Transaction.account_id == account_id)
        .order_by(Transaction.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return db.execute(stmt).scalars().all()

# ---------- Positions ----------
@app.get("/accounts/{account_id}/positions", tags=["Trading"])
def get_positions(account_id: int, db: Session = Depends(get_db)):
    account = db.get(TradingAccount, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    stmt = select(Transaction, Asset).join(Asset).where(Transaction.account_id == account_id)
    rows = db.execute(stmt).all()

    positions = {}
    for tx, asset in rows:
        symbol = asset.symbol
        if symbol not in positions:
            # ✅ Try fetching live Yahoo price
            try:
                live_price_data = price_provider.get_price(symbol)
                last_price = live_price_data["price"]
            except Exception:
                last_price = tx.price_at_trade  # fallback if Yahoo fails

            positions[symbol] = {
                "symbol": symbol,
                "quantity": 0,
                "avg_price": 0.0,
                "last_price": last_price,
            }

        if tx.trade_type == "BUY":
            total_cost = positions[symbol]["avg_price"] * positions[symbol]["quantity"] + tx.price_at_trade * tx.quantity
            positions[symbol]["quantity"] += tx.quantity
            if positions[symbol]["quantity"] > 0:
                positions[symbol]["avg_price"] = total_cost / positions[symbol]["quantity"]

        elif tx.trade_type == "SELL":
            positions[symbol]["quantity"] -= tx.quantity
            if positions[symbol]["quantity"] < 0:
                positions[symbol]["quantity"] = 0

    result = []
    for pos in positions.values():
        qty = pos["quantity"]
        last_price = pos["last_price"]
        avg_price = pos["avg_price"]
        market_value = qty * last_price
        unrealized_pl = (last_price - avg_price) * qty
        result.append({
            **pos,
            "market_value": market_value,
            "unrealized_pl": unrealized_pl,
        })

    return _round_numbers(result, 2)

# ---------- Summary ----------
@app.get("/accounts/{account_id}/summary", response_model=AccountSummaryOut, tags=["Trading"])
def get_summary(account_id: int, db: Session = Depends(get_db)):
    """
    Returns canonical account summary:
      - cash_balance (float, rounded 2dp)
      - invested_amount (float)
      - market_value (float)
      - unrealized_pnl (float)
      - portfolio_value (float) = cash_balance + market_value
      - positions_count (int)
    """
    account = db.get(TradingAccount, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Load all transactions joined with assets for the account
    stmt = select(Transaction, Asset).join(Asset).where(Transaction.account_id == account_id)
    rows = db.execute(stmt).all()

    # Track positions by symbol and compute weighted average buy price + net qty
    positions = {}  # symbol -> { "quantity": Decimal, "avg_price": Decimal }
    # We'll also track invested amount per symbol later from avg_price * qty
    for tx, asset in rows:
        symbol = asset.symbol
        if symbol not in positions:
            positions[symbol] = {"quantity": Decimal("0"), "avg_price": Decimal("0")}

        # convert values to Decimal for safe arithmetic
        qty_tx = Decimal(str(tx.quantity))
        price_tx = Decimal(str(tx.price_at_trade))

        if tx.trade_type == "BUY":
            # total cost so far (avg_price * qty) + new buy
            prev_qty = positions[symbol]["quantity"]
            prev_avg = positions[symbol]["avg_price"]
            total_cost = prev_avg * prev_qty + price_tx * qty_tx
            new_qty = prev_qty + qty_tx
            positions[symbol]["quantity"] = new_qty
            if new_qty > 0:
                positions[symbol]["avg_price"] = (total_cost / new_qty).quantize(Decimal("0.00000001"))
        elif tx.trade_type == "SELL":
            # reduce quantity (do not negative)
            new_qty = positions[symbol]["quantity"] - qty_tx
            positions[symbol]["quantity"] = new_qty if new_qty > 0 else Decimal("0")
            # We leave avg_price unchanged for simplicity (avg applies to remaining lots).
        else:
            # unknown trade_type - ignore
            continue

    # Compute market value and invested amount using live prices where available
    market_value_dec = Decimal("0")
    invested_amount_dec = Decimal("0")
    resolved_positions = []  # optional: if you want to include position details later

    for symbol, pos in positions.items():
        qty = pos["quantity"]
        if qty <= 0:
            continue

        # attempt live price, fallback to avg_price
        try:
            live_price_data = price_provider.get_price(symbol)
            live_price = Decimal(str(live_price_data.get("price", pos["avg_price"])))
        except Exception:
            live_price = Decimal(str(pos["avg_price"]))

        market_value_dec += qty * live_price
        invested_amount_dec += qty * Decimal(str(pos["avg_price"]))

        resolved_positions.append({
            "symbol": symbol,
            "net_quantity": float(qty),
            "avg_buy_price": float(pos["avg_price"]),
            "market_value": float((qty * live_price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
        })

    # cash balance from DB - convert to Decimal
    cash_balance_dec = Decimal(str(getattr(account, "cash_balance", 0)))

    # unrealized pnl = market - invested
    unrealized_pnl_dec = market_value_dec - invested_amount_dec

    # canonical total (portfolio_value) = cash + market_value
    portfolio_total_dec = cash_balance_dec + market_value_dec

    # helper to round Decimal to 2dp and return float
    def money_to_float(d: Decimal) -> float:
        if d is None:
            d = Decimal("0")
        return float(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

    response_payload = {
        "account_id": int(account.id),
        "cash_balance": money_to_float(cash_balance_dec),
        "invested_amount": money_to_float(invested_amount_dec),
        "market_value": money_to_float(market_value_dec),
        "unrealized_pnl": money_to_float(unrealized_pnl_dec),
        "portfolio_value": money_to_float(portfolio_total_dec),
        "positions_count": len([p for p in positions.values() if p["quantity"] > 0]),
    }

    # If you want to include the positions list in the response later,
    # add an appropriate field to AccountSummaryOut and return resolved_positions too.
    return response_payload

# ---------- Bulk Seed ----------
@app.post("/assets/bulk_seed", tags=["Trading"])
def bulk_seed(file_path: str = "assets.csv", db: Session = Depends(get_db)):
    BASE_DIR = FsPath(__file__).resolve().parent
    file = BASE_DIR / file_path

    if not file.exists():
        raise HTTPException(status_code=400, detail=f"File not found: {file}")

    created = []
    skipped = []

    with open(file, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            print("DEBUG row:", row)   # 👈 print to server log for debugging
            symbol = row.get("symbol", "").strip().upper()
            name = row.get("name", "").strip()
            try:
                last_price = float(row.get("last_price", 0))
            except ValueError:
                last_price = 0.0

            if not symbol or not name:
                continue

            if not db.scalar(select(Asset).where(Asset.symbol == symbol)):
                asset = Asset(symbol=symbol, name=name, last_price=last_price)
                db.add(asset)
                created.append(symbol)
            else:
                skipped.append(symbol)

    db.commit()
    return {"added": created, "skipped": skipped, "count": len(created)}

# ---------- Indicators Endpoints ----------
@app.get("/indicators/list")
def list_available_indicators():
    """List all available indicators"""
    indicators_list = [
        "SMA", "EMA", "RSI", "MACD", "BBANDS", "ATR", "OBV", "MFI", 
        "STOCH", "CCI", "WILLR", "ROC", "MOMENTUM", "VWAP", "DONCHIAN", "ADX", "CMF"
    ]
    return {
        "available_indicators": indicators_list,
        "total_count": len(indicators_list),
        "description": "All technical indicators available in the system"
    }

@app.get("/indicators/{symbol}")
def compute_indicator(
    symbol: str,
    name: str = Query("SMA", description="Indicator: SMA, EMA, RSI, MACD, BBANDS, ATR, OBV, MFI, ADX, STOCH, CCI, WILLR, ROC, MOMENTUM, CMF, VWAP, DONCHIAN"),
    period: int = Query(14),
    fast: int = Query(12),
    slow: int = Query(26), 
    signal: int = Query(9),
    mult: float = Query(2.0),
    decimals: int | None = Query(2, ge=0, le=6),
    series_len: int = Query(30, ge=10, le=500),
    data_period: str = Query("1mo"),
    data_interval: str = Query("1d"),
):
    try:
        # Use yfinance to get real data
        df = yf.download(symbol, period=data_period, interval=data_interval, auto_adjust=True)
        if df.empty:
            return {"error": f"No data found for {symbol}"}
        
        # Limit series length
        df = df.tail(series_len)
        close, high, low, vol = df["Close"], df["High"], df["Low"], df["Volume"]
        
        name_up = name.upper()
        
        # Calculate the requested indicator
        if name_up == "SMA":
            result = sma(close, period)
            params = {"period": period}
        elif name_up == "EMA":
            result = ema(close, period)
            params = {"period": period}
        elif name_up == "RSI":
            result = rsi(close, period)
            params = {"period": period}
        elif name_up == "MACD":
            result = macd(close, fast, slow, signal)
            params = {"fast": fast, "slow": slow, "signal": signal}
        elif name_up == "BBANDS":
            result = bollinger_bands(close, period, mult)
            params = {"period": period, "mult": mult}
        elif name_up == "ATR":
            result = atr(high, low, close, period)
            params = {"period": period}
        elif name_up == "OBV":
            result = obv(close, vol)
            params = {}
        elif name_up == "MFI":
            result = mfi(high, low, close, vol, period)
            params = {"period": period}
        elif name_up == "STOCH":
            result = stochastic(high, low, close, period)
            params = {"period": period}
        elif name_up == "CCI":
            result = cci(high, low, close, period)
            params = {"period": period}
        elif name_up == "WILLR":
            result = williams_r(high, low, close, period)
            params = {"period": period}
        elif name_up == "ROC":
            result = roc(close, period)
            params = {"period": period}
        elif name_up == "MOMENTUM":
            result = momentum(close, period)
            params = {"period": period}
        elif name_up == "VWAP":
            result = vwap(high, low, close, vol)
            params = {}
        elif name_up == "DONCHIAN":
            result = donchian(high, low, period)
            params = {"period": period}
        elif name_up == "ADX":
            # Simple ADX calculation
            tr1 = high - low
            tr2 = abs(high - close.shift())
            tr3 = abs(low - close.shift())
            tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
            atr_val = tr.rolling(period).mean()
            result = atr_val  # Simplified ADX as ATR
            params = {"period": period}
        elif name_up == "CMF":
            # Chaikin Money Flow
            mf_mult = ((close - low) - (high - close)) / (high - low)
            mf_vol = mf_mult * vol
            result = mf_vol.rolling(period).sum() / vol.rolling(period).sum()
            params = {"period": period}
        else:
            return {"error": f"Unknown indicator {name_up}. Available: SMA, EMA, RSI, MACD, BBANDS, ATR, OBV, MFI, STOCH, CCI, WILLR, ROC, MOMENTUM, VWAP, DONCHIAN, ADX, CMF"}

        if decimals is not None:
            result = round_numbers(result, decimals)

        # Format output based on result type
        if isinstance(result, pd.DataFrame):
            output = {}
            for col in result.columns:
                output[col] = result[col].round(2).fillna(value=None).tolist()
        else:
            output = result.round(2).fillna(value=None).tolist()

        return {
            "symbol": symbol.upper(),
            "indicator": name_up,
            "params": params | {"data_period": data_period, "data_interval": data_interval},
            "dates": df.index.strftime("%Y-%m-%d").tolist(),
            "ohlcv": {
                "open": df["Open"].round(2).tolist(),
                "high": high.round(2).tolist(),
                "low": low.round(2).tolist(),
                "close": close.round(2).tolist(),
                "volume": vol.astype(int).tolist(),
            },
            "output": output,
        }
    except Exception as e:
        return {"error": f"Failed to calculate {name_up} for {symbol}: {str(e)}"}

# ---------- Complete Indicators Analysis ----------
@app.get("/indicators", tags=["Indicators"])
def get_indicators(
    symbol: str = Query(..., description="Stock symbol, e.g. INFY.NS"),
    interval: str = Query("1d", description="Data interval (1d, 1h, 15m)"),
    lookback: str = Query("6mo", description="Lookback period, e.g. 6mo, 1y")
):
    try:
        df = yf.download(symbol, period=lookback, interval=interval, auto_adjust=True)
        if df.empty:
            return {"error": f"No data found for {symbol}"}

        close, high, low, vol = df["Close"], df["High"], df["Low"], df["Volume"]

        # Calculate all indicators
        indicators = {
            "SMA20": sma(close, 20),
            "EMA20": ema(close, 20),
            "RSI": rsi(close, 14),
            "MACD": macd(close),
            "Momentum": momentum(close, 10),
            "ROC": roc(close, 12),
            "WillR": williams_r(high, low, close, 14),
            "CCI": cci(high, low, close, 20),
            "Stochastic": stochastic(high, low, close),
            "BollingerBands": bollinger_bands(close),
            "ATR": atr(high, low, close, 14),
            "Donchian": donchian(high, low, 20),
            "OBV": obv(close, vol),
            "MFI": mfi(high, low, close, vol, 14),
            "VWAP": vwap(high, low, close, vol)
        }

        result = {
            "symbol": symbol,
            "params": {"lookback": lookback, "interval": interval},
            "dates": df.index.strftime("%Y-%m-%d").tolist(),
            "ohlcv": {
                "open": df["Open"].round(2).tolist(),
                "high": high.round(2).tolist(),
                "low": low.round(2).tolist(),
                "close": close.round(2).tolist(),
                "volume": vol.astype(int).tolist(),
            },
            "indicators": {}
        }

        for name, ind in indicators.items():
            if isinstance(ind, pd.DataFrame):
                for col in ind.columns:
                    result["indicators"][col] = ind[col].round(2).fillna(value=None).tolist()
            else:
                result["indicators"][name] = ind.round(2).fillna(value=None).tolist()

        return result

    except Exception as e:
        return {"error": f"Failed to fetch data for {symbol}: {str(e)}"}
    

from datetime import datetime, timedelta, timezone

@app.get("/markets/history")
def get_market_history(symbol: str = "BTCUSD", limit: int = Query(120, ge=1, le=1000)):
    """
    Temporary stub for price history.
    Returns fake OHLC data points for testing the frontend chart.
    """
    now = datetime.now(timezone.utc)
    data = []
    price = 45000.0
    for i in range(limit):
        ts = now - timedelta(minutes=limit - i)
        # simple random walk (replace with real data later)
        price += (0.5 - i % 2) * 20
        data.append({
            "timestamp": ts.isoformat(),
            "price": round(price, 2),
        })
    return {"symbol": symbol, "points": data}

