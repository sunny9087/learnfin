from typing import Sequence, List, Optional
from .base import _validate_series
from .registry import register

@register("RSI")
def rsi(series: Sequence[float], period: int = 14) -> List[Optional[float]]:
    """
    Relative Strength Index.
    Returns a list aligned with input; values before first full window are None.
    """
    if period <= 0:
        raise ValueError("period must be > 0")
    _validate_series(series, period + 1)

    gains: List[float] = []
    losses: List[float] = []

    for i in range(1, len(series)):
        change = float(series[i]) - float(series[i - 1])
        gains.append(max(change, 0.0))
        losses.append(abs(min(change, 0.0)))

    # seed with average gains/losses
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    out: List[Optional[float]] = [None] * len(series)
    rs = avg_gain / avg_loss if avg_loss != 0 else float("inf")
    out[period] = 100 - (100 / (1 + rs))

    # rest of RSI values
    for i in range(period + 1, len(series)):
        gain = gains[i - 1]
        loss = losses[i - 1]

        avg_gain = ((avg_gain * (period - 1)) + gain) / period
        avg_loss = ((avg_loss * (period - 1)) + loss) / period

        rs = avg_gain / avg_loss if avg_loss != 0 else float("inf")
        out[i] = 100 - (100 / (1 + rs))

    return out
