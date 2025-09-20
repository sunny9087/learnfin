from typing import Sequence, List, Optional
from .registry import register

@register("ADX")
def adx(
    highs: Sequence[float],
    lows: Sequence[float],
    closes: Sequence[float],
    period: int = 14
) -> List[Optional[float]]:
    """
    Average Directional Index (ADX).
    Measures trend strength using high, low, close.
    Output: values 0–100 (higher = stronger trend).
    """
    n = len(closes)
    if not (len(highs) == len(lows) == len(closes) == n):
        raise ValueError("all input series must be same length")

    if n < 2 * period:  # ⚠️ not enough data
        return [None] * n

    # True Range (TR), +DM, -DM
    tr, plus_dm, minus_dm = [], [], []
    for i in range(1, n):
        high_diff = highs[i] - highs[i - 1]
        low_diff = lows[i - 1] - lows[i]

        tr_val = max(
            highs[i] - lows[i],
            abs(highs[i] - closes[i - 1]),
            abs(lows[i] - closes[i - 1]),
        )
        tr.append(tr_val)

        plus_dm.append(high_diff if high_diff > low_diff and high_diff > 0 else 0)
        minus_dm.append(low_diff if low_diff > high_diff and low_diff > 0 else 0)

    atr, plus_di, minus_di, dx, adx_vals = [None] * n, [None] * n, [None] * n, [None] * n, [None] * n

    tr_sum = sum(tr[:period])
    plus_dm_sum = sum(plus_dm[:period])
    minus_dm_sum = sum(minus_dm[:period])

    atr[period] = tr_sum
    plus_di[period] = (100 * plus_dm_sum / tr_sum) if tr_sum else 0
    minus_di[period] = (100 * minus_dm_sum / tr_sum) if tr_sum else 0
    dx[period] = (
        100 * abs(plus_di[period] - minus_di[period]) / (plus_di[period] + minus_di[period])
        if (plus_di[period] + minus_di[period]) else 0
    )

    for i in range(period + 1, n):
        tr_sum = atr[i - 1] - (atr[i - 1] / period) + tr[i - 1]
        plus_dm_sum = plus_dm_sum - (plus_dm_sum / period) + plus_dm[i - 1]
        minus_dm_sum = minus_dm_sum - (minus_dm_sum / period) + minus_dm[i - 1]

        atr[i] = tr_sum
        plus_di[i] = (100 * plus_dm_sum / tr_sum) if tr_sum else 0
        minus_di[i] = (100 * minus_dm_sum / tr_sum) if tr_sum else 0

        dx[i] = (
            100 * abs(plus_di[i] - minus_di[i]) / (plus_di[i] + minus_di[i])
            if (plus_di[i] + minus_di[i]) else 0
        )

    # ADX = smoothed DX
    start = period
    end = 2 * period
    if end < n:  # only compute if enough data
        adx_vals[end] = sum(dx[start:end]) / period
        for i in range(end + 1, n):
            adx_vals[i] = ((adx_vals[i - 1] * (period - 1)) + dx[i]) / period

    return adx_vals
