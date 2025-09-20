from typing import Sequence, List, Optional
from .registry import register

@register("VWAP")
def vwap(
    highs: Sequence[float],
    lows: Sequence[float],
    closes: Sequence[float],
    volumes: Sequence[float]
) -> List[Optional[float]]:
    """
    Volume Weighted Average Price (VWAP).
    Formula:
      Typical Price = (High + Low + Close) / 3
      VWAP = cumulative(sum(Typical Price * Volume)) / cumulative(sum(Volume))
    Returns list aligned with input length.
    """
    n = len(closes)
    if not (len(highs) == len(lows) == len(closes) == len(volumes) == n):
        raise ValueError("all input series must be same length")

    out: List[Optional[float]] = [None] * n

    cum_pv = 0.0
    cum_vol = 0.0

    for i in range(n):
        tp = (highs[i] + lows[i] + closes[i]) / 3
        vol = volumes[i]

        cum_pv += tp * vol
        cum_vol += vol

        out[i] = cum_pv / cum_vol if cum_vol else None

    return out
