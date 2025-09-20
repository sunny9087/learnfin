# prices/routes.py
from fastapi import APIRouter, HTTPException, Query
from .mock import MockPriceProvider
from .yahoo import YahooPriceProvider
from .ohlcv import get_ohlcv

router = APIRouter(prefix="/prices", tags=["Prices"])

# Providers
mock_provider = MockPriceProvider()
yahoo_provider = YahooPriceProvider()

@router.get("/{symbol}")
def get_price(symbol: str, provider: str = Query("mock", enum=["mock", "yahoo"])):
    """
    Get latest price for a stock.
    
    provider=mock   → random mock data
    provider=yahoo  → real Yahoo Finance data
    """
    try:
        if provider == "yahoo":
            return yahoo_provider.get_price(symbol)
        return mock_provider.get_price(symbol)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching price: {e}")

@router.get("/{symbol}/ohlcv")
def get_ohlcv_endpoint(symbol: str, period: str = "1mo", interval: str = "1d"):
    """
    Get OHLCV historical data for a stock.
    Example: /prices/INFY.NS/ohlcv?period=1mo&interval=1d
    """
    try:
        return get_ohlcv(symbol, period=period, interval=interval)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching OHLCV data: {e}")

@router.get("/chart/{symbol}")
def get_chart(symbol: str, period: str = "1mo", interval: str = "1d"):
    """
    Chart endpoint: converts OHLCV arrays into candlestick format
    usable by TradingView Lightweight Charts.
    """
    try:
        raw = get_ohlcv(symbol, period=period, interval=interval)

        if not raw or "error" in raw:
            raise HTTPException(status_code=404, detail="No OHLCV data found")

        timestamps = raw.get("t", [])
        opens = raw.get("o", [])
        highs = raw.get("h", [])
        lows = raw.get("l", [])
        closes = raw.get("c", [])

        chart_data = []
        for i in range(min(len(timestamps), len(opens), len(highs), len(lows), len(closes))):
            chart_data.append({
                "time": int(timestamps[i]),   # UNIX timestamp
                "open": float(opens[i]),
                "high": float(highs[i]),
                "low": float(lows[i]),
                "close": float(closes[i]),
            })

        return {
            "symbol": symbol.upper(),
            "count": len(chart_data),
            "data": chart_data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chart error: {e}")
