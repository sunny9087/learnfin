from typing import Sequence, List, Optional
from .base import _validate_series
from .registry import register

@register("EMA")
def ema(series: Sequence[float], period: int = 14) -> List[Optional[float]]:
    """
    Exponential Moving Average.
    Returns a list aligned with input; values before first full window are None.
    """
    if period <= 0:
        raise ValueError("period must be > 0")
    _validate_series(series, period)

    out: List[Optional[float]] = [None] * len(series)
    multiplier = 2 / (period + 1)

    # first EMA value is just SMA of first 'period' prices
    sma = sum(float(series[i]) for i in range(period)) / period
    out[period - 1] = sma
    prev_ema = sma

    # rest are EMA formula
    for i in range(period, len(series)):
        price = float(series[i])
        ema_val = (price - prev_ema) * multiplier + prev_ema
        out[i] = ema_val
        prev_ema = ema_val

    return out
