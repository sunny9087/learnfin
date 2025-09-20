from typing import Sequence, List, Optional, Dict
from .base import _validate_series
from .registry import register

def _ema(series: Sequence[float], period: int) -> List[Optional[float]]:
    if period <= 0:
        raise ValueError("period must be > 0")
    _validate_series(series, period)
    out: List[Optional[float]] = [None] * len(series)
    k = 2 / (period + 1)
    sma = sum(float(series[i]) for i in range(period)) / period
    out[period - 1] = sma
    prev = sma
    for i in range(period, len(series)):
        price = float(series[i])
        prev = (price - prev) * k + prev
        out[i] = prev
    return out

@register("MACD")
def macd(
    series: Sequence[float],
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
    period: int = 0,  # accepted but ignored by design
) -> Dict[str, List[Optional[float]]]:
    """
    MACD with Signal & Histogram.
    Returns dict: {"macd": [...], "signal": [...], "hist": [...]}
    All lists are aligned with input; warm-up positions are None.
    """
    if fast >= slow:
        raise ValueError("fast period must be < slow period")
    _validate_series(series, slow)

    # 1) MACD line = EMA(fast) - EMA(slow)
    ema_fast = _ema(series, fast)
    ema_slow = _ema(series, slow)
    n = len(series)

    macd_line: List[Optional[float]] = [None] * n
    for i in range(n):
        if ema_fast[i] is not None and ema_slow[i] is not None:
            macd_line[i] = float(ema_fast[i]) - float(ema_slow[i])

    # 2) Signal line = EMA(MACD line, period=signal), aligned
    signal_line: List[Optional[float]] = [None] * n
    # find first index where macd_line is available
    start = next((i for i, v in enumerate(macd_line) if v is not None), None)
    if start is not None:
        # need at least 'signal' points of MACD to seed
        if n - start >= signal:
            # seed SMA of first 'signal' MACD values
            seed = sum(float(macd_line[i]) for i in range(start, start + signal)) / signal
            signal_line[start + signal - 1] = seed
            k = 2 / (signal + 1)
            prev = seed
            for i in range(start + signal, n):
                if macd_line[i] is None:
                    continue
                prev = (float(macd_line[i]) - prev) * k + prev
                signal_line[i] = prev

    # 3) Histogram = MACD - Signal (when both exist)
    hist: List[Optional[float]] = [None] * n
    for i in range(n):
        if macd_line[i] is not None and signal_line[i] is not None:
            hist[i] = float(macd_line[i]) - float(signal_line[i])

    return {"macd": macd_line, "signal": signal_line, "hist": hist}
