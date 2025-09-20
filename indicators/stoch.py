from typing import Sequence, List, Optional
from .registry import register

@register("STOCH")
def stochastic(
    highs: Sequence[float],
    lows: Sequence[float],
    closes: Sequence[float],
    k_period: int = 14,
    d_period: int = 3
) -> dict[str, List[Optional[float]]]:
    """
    Stochastic Oscillator (Fast %K and %D).
    %K = (Close - LowestLow) / (HighestHigh - LowestLow) * 100
    %D = SMA of %K over d_period
    Returns dict with {"%K": [...], "%D": [...]}
    """
    n = len(closes)
    if not (len(highs) == len(lows) == len(closes) == n):
        raise ValueError("all input series must be same length")

    k_values: List[Optional[float]] = [None] * n
    d_values: List[Optional[float]] = [None] * n

    for i in range(k_period - 1, n):
        highest_high = max(highs[i - k_period + 1:i + 1])
        lowest_low = min(lows[i - k_period + 1:i + 1])

        if highest_high != lowest_low:
            k_values[i] = (closes[i] - lowest_low) / (highest_high - lowest_low) * 100
        else:
            k_values[i] = 0.0

        if i >= k_period - 1 + d_period - 1:
            d_values[i] = sum(
                k for k in k_values[i - d_period + 1:i + 1] if k is not None
            ) / d_period

    return {"%K": k_values, "%D": d_values}
