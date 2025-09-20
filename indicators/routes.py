# indicators/routes.py

from fastapi import APIRouter, HTTPException, Query
from prices.ohlcv import get_ohlcv
import pandas as pd
import pandas_ta as ta

router = APIRouter(prefix="/indicators", tags=["Indicators"])


@router.get("/{symbol}")
def get_indicator(
    symbol: str,
    indicator: str = Query(..., description="Indicator type: SMA, EMA, RSI, MACD, BBANDS, ATR, OBV, MFI, CCI, ADX, WMA, DEMA, TEMA, HMA, STOCH, MOM, ROC, WILLR, CMF, VWAP, BBP"),
    period: int = Query(14, description="Lookback period (default 14)"),
    interval: str = Query("1d", description="Data interval (1d, 1h, etc.)"),
    lookback: str = Query("6mo", description="How much data to fetch (1mo, 3mo, 6mo, 1y)")
):
    """
    Get technical indicator values for a stock.
    Example: /indicators/INFY.NS?indicator=SMA&period=20
    """
    try:
        # Get OHLCV
        raw = get_ohlcv(symbol, period=lookback, interval=interval)
        if not raw or "error" in raw:
            raise HTTPException(status_code=404, detail=f"No OHLCV data for {symbol}")

        df = pd.DataFrame({
            "date": pd.to_datetime(raw["t"], unit="s"),
            "open": raw["o"],
            "high": raw["h"],
            "low": raw["l"],
            "close": raw["c"],
            "volume": raw["v"],
        })

        if df.empty:
            raise HTTPException(status_code=404, detail=f"No data available for {symbol}")

        indicator = indicator.upper()
        result = None

        # --- Trend Indicators ---
        if indicator == "SMA":
            df["SMA"] = ta.sma(df["close"], length=period)
            result = df[["date", "SMA"]].dropna()

        elif indicator == "EMA":
            df["EMA"] = ta.ema(df["close"], length=period)
            result = df[["date", "EMA"]].dropna()

        elif indicator == "WMA":
            df["WMA"] = ta.wma(df["close"], length=period)
            result = df[["date", "WMA"]].dropna()

        elif indicator == "DEMA":
            df["DEMA"] = ta.dema(df["close"], length=period)
            result = df[["date", "DEMA"]].dropna()

        elif indicator == "TEMA":
            df["TEMA"] = ta.tema(df["close"], length=period)
            result = df[["date", "TEMA"]].dropna()

        elif indicator == "HMA":
            df["HMA"] = ta.hma(df["close"], length=period)
            result = df[["date", "HMA"]].dropna()

        # --- Momentum ---
        elif indicator == "RSI":
            df["RSI"] = ta.rsi(df["close"], length=period)
            result = df[["date", "RSI"]].dropna()

        elif indicator == "MACD":
            macd = ta.macd(df["close"])
            result = pd.concat([df["date"], macd], axis=1).dropna()

        elif indicator == "STOCH":
            stoch = ta.stoch(df["high"], df["low"], df["close"])
            result = pd.concat([df["date"], stoch], axis=1).dropna()

        elif indicator == "CCI":
            df["CCI"] = ta.cci(df["high"], df["low"], df["close"], length=period)
            result = df[["date", "CCI"]].dropna()

        elif indicator == "MOM":
            df["MOM"] = ta.mom(df["close"], length=period)
            result = df[["date", "MOM"]].dropna()

        elif indicator == "ROC":
            df["ROC"] = ta.roc(df["close"], length=period)
            result = df[["date", "ROC"]].dropna()

        elif indicator == "WILLR":
            df["WILLR"] = ta.willr(df["high"], df["low"], df["close"], length=period)
            result = df[["date", "WILLR"]].dropna()

        # --- Volatility ---
        elif indicator == "BBANDS":
            bb = ta.bbands(df["close"], length=period)
            result = pd.concat([df["date"], bb], axis=1).dropna()

        elif indicator == "ATR":
            df["ATR"] = ta.atr(df["high"], df["low"], df["close"], length=period)
            result = df[["date", "ATR"]].dropna()

        elif indicator == "BBP":
            df["BBP"] = ta.bbp(df["close"], length=period)
            result = df[["date", "BBP"]].dropna()

        # --- Volume ---
        elif indicator == "OBV":
            df["OBV"] = ta.obv(df["close"], df["volume"])
            result = df[["date", "OBV"]].dropna()

        elif indicator == "MFI":
            df["MFI"] = ta.mfi(df["high"], df["low"], df["close"], df["volume"], length=period)
            result = df[["date", "MFI"]].dropna()

        elif indicator == "CMF":
            df["CMF"] = ta.cmf(df["high"], df["low"], df["close"], df["volume"], length=period)
            result = df[["date", "CMF"]].dropna()

        elif indicator == "VWAP":
            df["VWAP"] = ta.vwap(df["high"], df["low"], df["close"], df["volume"])
            result = df[["date", "VWAP"]].dropna()

        elif indicator == "ADX":
            adx = ta.adx(df["high"], df["low"], df["close"], length=period)
            result = pd.concat([df["date"], adx], axis=1).dropna()

        else:
            raise HTTPException(status_code=400, detail=f"Indicator {indicator} not implemented")

        if result is None or result.empty:
            raise HTTPException(status_code=404, detail=f"No values for {indicator}")

        # Convert to JSON
        return {
            "symbol": symbol.upper(),
            "indicator": indicator,
            "period": period,
            "count": len(result),
            "values": result.to_dict(orient="records")
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating indicator: {str(e)}")
