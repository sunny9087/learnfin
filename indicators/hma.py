from typing import Sequence, List, Optional
from math import sqrt, floor
from .base import _validate_series
from .registry import register

def _wma(vals: Sequence[float], period: int) -> List[Optional[float]]:
    _validate_series(vals, period)
    n = len(vals)
    out: List[Optional[float]] = [None] * n
    denom = period * (period + 1) / 2.0
    for i in range(period - 1, n):
        weighted = 0.0
        for k in range(period):
            price = float(vals[i - k])
            weight = period - k  # newest gets biggest weight
            weighted += price * weight
        out[i] = weighted / denom
    return out

@register("HMA")
def hma(series: Sequence[float], period: int = 20) -> List[Optional[float]]:
    """
    Hull Moving Average:
      HMA(p) = WMA( 2*WMA(p/2) - WMA(p), sqrt(p) )
    """
    if period <= 1:
        raise ValueError("period must be > 1")
    _validate_series(series, period)
    p_half = max(2, period // 2)
    p_sqrt = max(2, int(floor(sqrt(period))))

    wma_half = _wma(series, p_half)
    wma_full = _wma(series, period)

    # 2*WMA(p/2) - WMA(p)
    temp: List[float] = [0.0] * len(series)
    for i in range(len(series)):
        a = wma_half[i]
        b = wma_full[i]
        temp[i] = (2.0 * float(a) - float(b)) if (a is not None and b is not None) else 0.0

    hma_vals = _wma(temp, p_sqrt)
    return hma_vals
