# prices/yahoo.py

import yfinance as yf
from datetime import datetime
from typing import Dict, Any
from .base import PriceProvider


class YahooPriceProvider(PriceProvider):
    """Yahoo Finance provider using yfinance."""

    def get_price(self, symbol: str) -> Dict[str, Any]:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="1d", interval="1m")  # latest intraday data

        if data.empty:
            raise ValueError(f"No price data found for {symbol}")

        # Get last row
        last_row = data.iloc[-1]

        return {
            "symbol": symbol.upper(),
            "price": round(last_row["Close"], 2),
            "timestamp": datetime.utcnow().isoformat()
        }
