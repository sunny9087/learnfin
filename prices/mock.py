# prices/mock.py
import random
from datetime import datetime
from typing import Dict, Any
from .base import PriceProvider

class MockPriceProvider(PriceProvider):
    """Mock provider that returns random prices (for testing)."""

    def __init__(self):
        self.prices = {}

    def get_price(self, symbol: str) -> Dict[str, Any]:
        base = self.prices.get(symbol, random.uniform(100, 200))
        # simulate small fluctuation
        new_price = base + random.uniform(-2, 2)
        self.prices[symbol] = new_price

        return {
            "symbol": symbol.upper(),
            "price": round(new_price, 2),
            "timestamp": datetime.utcnow().isoformat()
        }
