from typing import Sequence, List, Optional
from .base import _validate_series
from .registry import register

@register("SMA")
def sma(series: Sequence[float], period: int = 14) -> List[Optional[float]]:
    """
    Simple Moving Average.
    Returns a list aligned with input; values before first full window are None.
    """
    if period <= 0:
        raise ValueError("period must be > 0")
    _validate_series(series, period)

    out: List[Optional[float]] = [None] * len(series)
    window_sum = 0.0
    for i, v in enumerate(series):
        window_sum += float(v)
        if i >= period:
            window_sum -= float(series[i - period])
        if i >= period - 1:
            out[i] = window_sum / period
    return out
