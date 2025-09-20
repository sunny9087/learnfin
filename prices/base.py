# prices/base.py
from abc import ABC, abstractmethod
from typing import Dict, Any

class PriceProvider(ABC):
    """Abstract base class for price providers."""

    @abstractmethod
    def get_price(self, symbol: str) -> Dict[str, Any]:
        """Return latest price info for a symbol."""
        pass
