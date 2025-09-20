from typing import Sequence, List, Optional, Dict
from .base import _validate_series
from .registry import register
import math

@register("BBANDS")
def bbands(series: Sequence[float], period: int = 20, mult: float = 2.0) -> Dict[str, List[Optional[float]]]:
    """
    Bollinger Bands (upper, middle, lower).
    - middle = SMA(period)
    - upper = SMA + mult * std
    - lower = SMA - mult * std
    Returns a dict of lists, each aligned with input and padded with None.
    """
    if period <= 0:
        raise ValueError("period must be > 0")
    if mult <= 0:
        raise ValueError("mult must be > 0")
    _validate_series(series, period)

    n = len(series)
    middle: List[Optional[float]] = [None] * n
    upper:  List[Optional[float]] = [None] * n
    lower:  List[Optional[float]] = [None] * n

    # rolling window using sum & sumsq for stddev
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
            # population stddev over the window
            var = (window_sumsq / period) - (mean * mean)
            std = math.sqrt(var) if var > 0 else 0.0

            middle[i] = mean
            upper[i] = mean + mult * std
            lower[i] = mean - mult * std

    return {"upper": upper, "middle": middle, "lower": lower}
