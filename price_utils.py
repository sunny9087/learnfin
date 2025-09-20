import yfinance as yf

def get_ohlcv(symbol: str, period: str = "1mo", interval: str = "1d") -> dict[str, list[float]]:
    """
    Fetch OHLCV data using yfinance.
    Returns a dict with lists:
      { "open": [...], "high": [...], "low": [...], "close": [...], "volume": [...] }
    """
    ticker = yf.Ticker(symbol)
    hist = ticker.history(period=period, interval=interval)
    if hist.empty:
        return {}
    return {
        "open": hist["Open"].dropna().tolist(),
        "high": hist["High"].dropna().tolist(),
        "low": hist["Low"].dropna().tolist(),
        "close": hist["Close"].dropna().tolist(),
        "volume": hist["Volume"].dropna().tolist(),
    }
