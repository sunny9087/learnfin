from typing import Sequence, List, Optional
from .registry import register

@register("CMF")
def cmf(
    highs: Sequence[float],
    lows: Sequence[float],
    closes: Sequence[float],
    volumes: Sequence[float],
    period: int = 20
) -> List[Optional[float]]:
    """
    Chaikin Money Flow (CMF).
    Combines price and volume to show buying/selling pressure.
    Formula:
      MF Multiplier = ((Close - Low) - (High - Close)) / (High - Low)
      MF Volume = MF Multiplier * Volume
      CMF = sum(MF Volume over N) / sum(Volume over N)
    """
    n = len(closes)
    if not (len(highs) == len(lows) == len(closes) == len(volumes) == n):
        raise ValueError("all input series must be same length")

    out: List[Optional[float]] = [None] * n

    for i in range(period - 1, n):
        mf_vol_sum = 0.0
        vol_sum = 0.0
        for j in range(i - period + 1, i + 1):
            high, low, close, vol = highs[j], lows[j], closes[j], volumes[j]
            if high != low:
                mfm = ((close - low) - (high - close)) / (high - low)
            else:
                mfm = 0
            mf_vol_sum += mfm * vol
            vol_sum += vol

        out[i] = mf_vol_sum / vol_sum if vol_sum else 0.0

    return out
