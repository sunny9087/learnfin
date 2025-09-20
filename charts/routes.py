# charts/routes.py

from fastapi import APIRouter, HTTPException, Query
from prices.ohlcv import get_ohlcv
import pandas as pd
import pandas_ta as ta
import time

router = APIRouter(prefix="/chart", tags=["Chart"])


@router.get("/{symbol}")
def get_chart_data(
    symbol: str,
    period: str = Query("1mo", description="History period (1mo, 3mo, 6mo, 1y, etc.)"),
    interval: str = Query("1d", description="Data interval (1m, 5m, 1h, 1d, 1wk, etc.)"),
    indicators: str = Query(None, description="Comma-separated indicators: SMA,EMA,RSI,MACD"),
    ind_period: int = Query(14, description="Lookback period (default 14)")
):
    """
    Return OHLCV data in TradingView-compatible format.
    Supports multiple indicators overlay.
    Example: /chart/INFY.NS?indicators=SMA,RSI&period=20
    """
    try:
        ohlcv = get_ohlcv(symbol, period=period, interval=interval)
        if "error" in ohlcv:
            raise HTTPException(status_code=404, detail=ohlcv["error"])

        df = pd.DataFrame(ohlcv["data"])

        # ✅ Convert to numeric
        for col in ["open", "high", "low", "close", "volume"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        # --- Chart Data ---
        response = {
            "t": [int(time.mktime(pd.to_datetime(x).timetuple())) for x in df["date"]],
            "o": df["open"].round(2).tolist(),
            "h": df["high"].round(2).tolist(),
            "l": df["low"].round(2).tolist(),
            "c": df["close"].round(2).tolist(),
            "v": df["volume"].astype(int).tolist()
        }

        # --- Indicators Overlay ---
        if indicators:
            for ind in indicators.split(","):
                ind = ind.strip().upper()
                if ind == "SMA":
                    df["SMA"] = ta.sma(df["close"], length=ind_period)
                    response["SMA"] = df["SMA"].round(2).fillna(None).tolist()
                elif ind == "EMA":
                    df["EMA"] = ta.ema(df["close"], length=ind_period)
                    response["EMA"] = df["EMA"].round(2).fillna(None).tolist()
                elif ind == "RSI":
                    df["RSI"] = ta.rsi(df["close"], length=ind_period)
                    response["RSI"] = df["RSI"].round(2).fillna(None).tolist()
                elif ind == "MACD":
                    macd = ta.macd(df["close"])
                    if macd is not None:
                        df = pd.concat([df, macd], axis=1)
                        for col in macd.columns:
                            response[col] = df[col].round(2).fillna(None).tolist()
                else:
                    raise HTTPException(status_code=400, detail=f"Indicator {ind} not supported in chart overlay")

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating chart data: {e}")
