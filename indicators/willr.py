from typing import Sequence, List, Optional
from .base import _validate_series
from .registry import register

@register("WILLR")
def williams_percent_r(series: Sequence[float], period: int = 14) -> List[Optional[float]]:
    """
    Williams %R (close-only version using rolling max/min of close).
    %R = 100 * (Close - HighestHigh) / (HighestHigh - LowestLow)
    Result ranges ~ -100 to 0. Warm-up entries are None.
    """
    if period <= 0:
        raise ValueError("period must be > 0")
    _validate_series(series, period)

    n = len(series)
    out: List[Optional[float]] = [None] * n

    for i in range(period - 1, n):
        window = [float(series[j]) for j in range(i - period + 1, i + 1)]
        hh = max(window)
        ll = min(window)
        denom = (hh - ll)
        if denom != 0:
            out[i] = 100.0 * (float(series[i]) - hh) / denom  # typically in [-100, 0]
        else:
            out[i] = 0.0
    return out
