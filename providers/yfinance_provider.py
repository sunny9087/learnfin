import yfinance as yf

def get_price(symbol: str) -> float:
    """Get the latest closing price from Yahoo Finance."""
    ticker = yf.Ticker(symbol)
    hist = ticker.history(period="1d", interval="1m")
    if hist.empty:
        return None
    return round(hist["Close"].iloc[-1], 2)


def get_ohlcv(symbol: str, period: str = "1mo", interval: str = "1d"):
    """Get OHLCV data from Yahoo Finance."""
    ticker = yf.Ticker(symbol)
    hist = ticker.history(period=period, interval=interval)
    if hist.empty:
        return None

    return {
        "open": hist["Open"].round(2).tolist(),
        "high": hist["High"].round(2).tolist(),
        "low": hist["Low"].round(2).tolist(),
        "close": hist["Close"].round(2).tolist(),
        "volume": hist["Volume"].fillna(0).astype(int).tolist(),
    }
