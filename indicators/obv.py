from typing import Sequence, List, Optional
from .registry import register

@register("OBV")
def obv(closes: Sequence[float], volumes: Sequence[float]) -> List[Optional[float]]:
    """
    On Balance Volume (OBV).
    OBV = cumulative volume, adds if price up, subtracts if price down.
    Needs close and volume series of same length.
    """
    if len(closes) != len(volumes):
        raise ValueError("closes and volumes must be same length")

    n = len(closes)
    out: List[Optional[float]] = [None] * n
    if n == 0:
        return out

    obv_val = 0.0
    out[0] = obv_val
    for i in range(1, n):
        if closes[i] > closes[i - 1]:
            obv_val += volumes[i]
        elif closes[i] < closes[i - 1]:
            obv_val -= volumes[i]
        out[i] = obv_val
    return out
