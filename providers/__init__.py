# providers/__init__.py

USE_PROVIDER = "mock"   # 👈 change to "yfinance" when you want real data

if USE_PROVIDER == "mock":
    from .mock import get_price, get_ohlcv
elif USE_PROVIDER == "yfinance":
    from .yfinance_provider import get_price, get_ohlcv
else:
    raise ValueError(f"Unknown provider: {USE_PROVIDER}")

__all__ = ["get_price", "get_ohlcv"]
