from typing import Sequence, List, Optional
from .base import _validate_series
from .registry import register

@register("ROC")
def roc(series: Sequence[float], period: int = 14) -> List[Optional[float]]:
    """
    Rate of Change (%). 
    ROC[i] = ((price[i] / price[i - period]) - 1) * 100
    Returns list aligned with input; first `period` values are None.
    """
    if period <= 0:
        raise ValueError("period must be > 0")
    _validate_series(series, period + 1)

    out: List[Optional[float]] = [None] * len(series)
    for i in range(period, len(series)):
        prev = float(series[i - period])
        curr = float(series[i])
        if prev != 0:
            out[i] = ((curr / prev) - 1.0) * 100.0
        else:
            out[i] = None
    return out
