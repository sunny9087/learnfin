from typing import Sequence, List, Optional
from .base import _validate_series
from .registry import register

def _ema(series: Sequence[float], period: int) -> List[Optional[float]]:
    if period <= 0:
        raise ValueError("period must be > 0")
    _validate_series(series, period)
    out: List[Optional[float]] = [None] * len(series)
    k = 2 / (period + 1)
    sma = sum(float(series[i]) for i in range(period)) / period
    out[period - 1] = sma
    prev = sma
    for i in range(period, len(series)):
        price = float(series[i])
        prev = (price - prev) * k + prev
        out[i] = prev
    return out

@register("DEMA")
def dema(series: Sequence[float], period: int = 20) -> List[Optional[float]]:
    """
    Double Exponential Moving Average: DEMA = 2*EMA - EMA(EMA)
    """
    _validate_series(series, period)
    ema1 = _ema(series, period)
    # build ema1_clean with zeros for None so second EMA aligns
    ema1_clean = [x if x is not None else 0.0 for x in ema1]
    ema2 = _ema(ema1_clean, period)

    out: List[Optional[float]] = [None] * len(series)
    for i in range(len(series)):
        if ema1[i] is not None and ema2[i] is not None:
            out[i] = 2.0 * float(ema1[i]) - float(ema2[i])
    return out
