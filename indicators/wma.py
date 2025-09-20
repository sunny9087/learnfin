from typing import Sequence, List, Optional
from .base import _validate_series
from .registry import register

@register("WMA")
def wma(series: Sequence[float], period: int = 10) -> List[Optional[float]]:
    """
    Weighted Moving Average with linear weights 1..period (highest weight on newest).
    Returns list aligned with input; first period-1 are None.
    """
    if period <= 1:
        raise ValueError("period must be > 1")
    _validate_series(series, period)

    n = len(series)
    out: List[Optional[float]] = [None] * n
    denom = period * (period + 1) / 2.0  # sum of 1..period

    for i in range(period - 1, n):
        weighted = 0.0
        # newest point gets highest weight 'period'
        for k in range(period):
            price = float(series[i - k])
            weight = period - k
            weighted += price * weight
        out[i] = weighted / denom

    return out
