from typing import Sequence, List, Optional
from .base import _validate_series
from .registry import register

@register("MOM")
def momentum(series: Sequence[float], period: int = 10) -> List[Optional[float]]:
    """
    Momentum = price[i] - price[i - period]
    Returns list aligned with input; first `period` values are None.
    """
    if period <= 0:
        raise ValueError("period must be > 0")
    _validate_series(series, period + 1)

    out: List[Optional[float]] = [None] * len(series)
    for i in range(period, len(series)):
        out[i] = float(series[i]) - float(series[i - period])
    return out
