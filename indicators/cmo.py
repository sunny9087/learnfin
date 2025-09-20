from typing import Sequence, List, Optional
from .base import _validate_series
from .registry import register

@register("CMO")
def cmo(series: Sequence[float], period: int = 14) -> List[Optional[float]]:
    """
    Chande Momentum Oscillator:
      CMO = 100 * (sum_up - sum_down) / (sum_up + sum_down) over 'period'
    Close-only; returns [-100,100]. Warm-up = None.
    """
    if period <= 0:
        raise ValueError("period must be > 0")
    _validate_series(series, period + 1)

    n = len(series)
    out: List[Optional[float]] = [None] * n
    ups: List[float] = [0.0] * n
    downs: List[float] = [0.0] * n

    # compute day-to-day ups/downs
    for i in range(1, n):
        diff = float(series[i]) - float(series[i - 1])
        ups[i] = max(diff, 0.0)
        downs[i] = max(-diff, 0.0)

    # rolling sums
    sum_up = 0.0
    sum_dn = 0.0
    for i in range(1, n):
        sum_up += ups[i]
        sum_dn += downs[i]
        if i > period:
            sum_up -= ups[i - period]
            sum_dn -= downs[i - period]
        if i >= period:
            denom = (sum_up + sum_dn)
            out[i] = 100.0 * (sum_up - sum_dn) / denom if denom != 0 else 0.0
    return out
