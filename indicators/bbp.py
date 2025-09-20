from typing import Sequence, List, Optional
from .base import _validate_series
from .registry import register
import math

@register("BBP")
def bollinger_percent_b(series: Sequence[float], period: int = 20, mult: float = 2.0) -> List[Optional[float]]:
    """
    Bollinger %B
    %B = (price - lower) / (upper - lower)
    where:
      middle = SMA(period)
      std = rolling stddev over 'period'
      upper = middle + mult * std
      lower = middle - mult * std
    Returns a list aligned with input; first period-1 are None.
    """
    if period <= 0:
        raise ValueError("period must be > 0")
    if mult <= 0:
        raise ValueError("mult must be > 0")
    _validate_series(series, period)

    n = len(series)
    out: List[Optional[float]] = [None] * n

    window_sum = 0.0
    window_sumsq = 0.0

    for i, v in enumerate(series):
        x = float(v)
        window_sum += x
        window_sumsq += x * x

        if i >= period:
            x_old = float(series[i - period])
            window_sum -= x_old
            window_sumsq -= x_old * x_old

        if i >= period - 1:
            mean = window_sum / period
            var = (window_sumsq / period) - (mean * mean)
            std = math.sqrt(var) if var > 0 else 0.0
            upper = mean + mult * std
            lower = mean - mult * std
            denom = (upper - lower)
            out[i] = (x - lower) / denom if denom != 0 else None

    return out
