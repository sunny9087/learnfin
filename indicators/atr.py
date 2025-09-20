from typing import Sequence, List, Optional
from .base import _validate_series
from .registry import register

@register("ATR")
def atr(
    highs: Sequence[float],
    lows: Sequence[float],
    closes: Sequence[float],
    period: int = 14
) -> List[Optional[float]]:
    """
    Average True Range (ATR).
    Needs high, low, close series of same length.
    """
    if period <= 0:
        raise ValueError("period must be > 0")
    n = len(closes)
    if not (len(highs) == len(lows) == n):
        raise ValueError("high, low, close must be same length")
    _validate_series(closes, period + 1)

    trs: List[Optional[float]] = [None] * n  # True Range
    for i in range(1, n):
        high = float(highs[i])
        low = float(lows[i])
        prev_close = float(closes[i - 1])
        tr = max(high - low, abs(high - prev_close), abs(low - prev_close))
        trs[i] = tr

    atrs: List[Optional[float]] = [None] * n
    if n > period:
        first_atr = sum(x for x in trs[1:period + 1] if x is not None) / period
        atrs[period] = first_atr
        prev = first_atr
        for i in range(period + 1, n):
            if trs[i] is not None:
                prev = (prev * (period - 1) + trs[i]) / period
                atrs[i] = prev
    return atrs
