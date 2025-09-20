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

@register("TEMA")
def tema(series: Sequence[float], period: int = 20) -> List[Optional[float]]:
    """
    Triple Exponential Moving Average:
    TEMA = 3*EMA1 - 3*EMA2 + EMA3
    """
    _validate_series(series, period)
    ema1 = _ema(series, period)
    ema1_c = [x if x is not None else 0.0 for x in ema1]
    ema2 = _ema(ema1_c, period)
    ema2_c = [x if x is not None else 0.0 for x in ema2]
    ema3 = _ema(ema2_c, period)

    out: List[Optional[float]] = [None] * len(series)
    for i in range(len(series)):
        if ema1[i] is not None and ema2[i] is not None and ema3[i] is not None:
            out[i] = 3.0 * float(ema1[i]) - 3.0 * float(ema2[i]) + float(ema3[i])
    return out
