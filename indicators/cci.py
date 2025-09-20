from typing import Sequence, List, Optional
from .base import _validate_series
from .registry import register

@register("CCI")
def cci(series: Sequence[float], period: int = 20) -> List[Optional[float]]:
    """
    Commodity Channel Index (close-only version).
    CCI = (price - SMA) / (0.015 * mean_deviation)
    Returns list aligned with input; warm-up = None.
    """
    if period <= 0:
        raise ValueError("period must be > 0")
    _validate_series(series, period)

    n = len(series)
    out: List[Optional[float]] = [None] * n

    for i in range(period - 1, n):
        window = [float(series[j]) for j in range(i - period + 1, i + 1)]
        sma = sum(window) / period
        mean_dev = sum(abs(x - sma) for x in window) / period
        if mean_dev != 0:
            out[i] = (float(series[i]) - sma) / (0.015 * mean_dev)
        else:
            out[i] = 0.0

    return out
