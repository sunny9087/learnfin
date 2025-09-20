import random
from datetime import datetime, timedelta

# Simple mock price provider
def get_price(symbol: str) -> float:
    """Return a mock current price for a symbol."""
    base = {
        "INFY": 1600,
        "TCS": 3800,
        "AAPL": 190,
        "TSLA": 230,
    }.get(symbol.upper(), 100.0)
    return round(base * (0.95 + random.random() * 0.1), 2)

def get_ohlcv(symbol: str, period: str = "1mo", interval: str = "1d", days: int = 30):
    """Return mock OHLCV data (Open/High/Low/Close/Volume) for testing."""
    today = datetime.today()
    data = {
        "open": [],
        "high": [],
        "low": [],
        "close": [],
        "volume": [],
    }
    price = get_price(symbol)
    for i in range(days):
        date = today - timedelta(days=days - i)
        change = (random.random() - 0.5) * 0.05  # ±5%
        open_price = price * (1 + change)
        close_price = open_price * (1 + (random.random() - 0.5) * 0.05)
        high = max(open_price, close_price) * (1 + random.random() * 0.02)
        low = min(open_price, close_price) * (1 - random.random() * 0.02)
        volume = random.randint(1000, 5000)

        data["open"].append(round(open_price, 2))
        data["high"].append(round(high, 2))
        data["low"].append(round(low, 2))
        data["close"].append(round(close_price, 2))
        data["volume"].append(volume)

    return data
