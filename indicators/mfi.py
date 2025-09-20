
from typing import Sequence, List, Optional
from .registry import register

@register("MFI")
def mfi(
    highs: Sequence[float],
    lows: Sequence[float],
    closes: Sequence[float],
    volumes: Sequence[float],
    period: int = 14
) -> List[Optional[float]]:
    """
    Money Flow Index (MFI).
    Uses high, low, close, volume.
    Output is between 0 and 100.
    """
    n = len(closes)
    if not (len(highs) == len(lows) == len(volumes) == n):
        raise ValueError("all input series must be same length")

    # typical price = (H+L+C)/3
    typical_prices = [(float(highs[i]) + float(lows[i]) + float(closes[i])) / 3 for i in range(n)]

    raw_money_flow = [typical_prices[i] * float(volumes[i]) for i in range(n)]

    mfi_vals: List[Optional[float]] = [None] * n

    for i in range(period, n):
        pos_flow = 0.0
        neg_flow = 0.0
        for j in range(i - period + 1, i + 1):
            if typical_prices[j] > typical_prices[j - 1]:
                pos_flow += raw_money_flow[j]
            elif typical_prices[j] < typical_prices[j - 1]:
                neg_flow += raw_money_flow[j]
        if neg_flow == 0:
            mfi_vals[i] = 100.0
        else:
            money_ratio = pos_flow / neg_flow
            mfi_vals[i] = 100.0 - (100.0 / (1 + money_ratio))
    return mfi_vals
