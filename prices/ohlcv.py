# prices/ohlcv.py

import yfinance as yf
import pandas as pd
from typing import Dict, Any, List


def get_ohlcv(symbol: str, period: str = "1mo", interval: str = "1d") -> Dict[str, Any]:
    """
    Fetch OHLCV data for a given symbol using Yahoo Finance.
    period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 5y, max
    interval: 1m, 5m, 15m, 1h, 1d, 1wk, 1mo
    """
    ticker = yf.Ticker(symbol)
    data = ticker.history(period=period, interval=interval)

    if data.empty:
        return {"error": f"No OHLCV data available for {symbol}"}

    # Reset index so Date is a column
    data.reset_index(inplace=True)

    candles: List[Dict[str, Any]] = []
    for _, row in data.iterrows():
        candles.append({
            "date": row["Date"].strftime("%Y-%m-%d %H:%M:%S"),
            "open": round(row["Open"], 2),
            "high": round(row["High"], 2),
            "low": round(row["Low"], 2),
            "close": round(row["Close"], 2),
            "volume": int(row["Volume"])
        })

    return {
        "symbol": symbol.upper(),
        "period": period,
        "interval": interval,
        "data": candles
    }
